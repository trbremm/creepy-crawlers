"""Fresh combinations and local interventions. Run after generating parts_lab."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from .cajal_school import SEEDS
from .escher_parts import (HOME, EXAMPLES, parts, pixels, train, make, spread,
                           dump, digest, illustration)

CHANGE="A sage body with six segments, a pair of wings on segment {}, a head, two eyes and two antennae."
TESTS=[CHANGE.format(i) for i in (1,5)]


def box(hole):
    walls=[y*17+x for y in range(3,14) for x in range(3,14)
           if x in (3,13) or y in (3,13)]
    if hole: walls.remove(8*17+13)
    return dict(w=17,h=17,seed=8*17+8,walls=walls)


def exercise(out):
    scores=[]
    boards=[]
    for seed in SEEDS:
        pupil=train(seed)
        if seed==11:
            assert pupil==json.loads((HOME/"school.json").read_bytes())
        descriptions=list(EXAMPLES.values())+TESTS
        plans=parts.parse(descriptions,pupil["reader"])
        for text,items in zip(descriptions,plans,strict=True):
            tokens=parts.tokenize(text)
            reference=parts.GRAMMAR.parse([k for k,v in tokens])
            assert reference["ok"] and items==parts.lower(reference["tree"],tokens)
        for i,plan in enumerate(plans[-2:]):
            _,anatomy=illustration.compile_card(plan)
            wings=[m for m in anatomy["mounts"] if m["part"]=="wing"]
            assert len(wings)==2 and all(m["segment"]==(1,5)[i] for m in wings)
        whole,broken=spread(pupil,[box(False),box(True)])
        cut,=spread(pupil,[box(False)],dict(split=True))
        assert not whole["leak"] and broken["leak"] and len(cut["history"])==1
        assert sum(map(len,whole["history"]))==81
        for t,step in enumerate(whole["history"]):
            assert all(abs(j%17-8)+abs(j//17-8)==t for j,_ in step)
        example_images=[]
        for i,plan in enumerate(plans[-2:]):
            with TemporaryDirectory() as tmp:
                folder=out/f"mount-{i}" if seed==11 else Path(tmp)
                board,entries,results=make(TESTS[i],plan,pupil,folder)
            example_images.append(digest(board))
            if seed==11:
                boards.append(board)
        assert example_images[0]!=example_images[1]
        scores.append(dict(seed=seed,matching_parses=len(plans),frozen=pupil["frozen_correct"],
                           sealed_cells=81,leak_tick=len(broken["history"])-1,
                           split_cells=1,images=example_images))
    assert all(r["images"]==scores[0]["images"] for r in scores)
    pixels.png(out/"move.png",pixels.gallery(boards),4)
    dump(out/"checks.json",scores)
    return scores


if __name__=="__main__":
    print(exercise(HOME))
