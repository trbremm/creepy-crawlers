"""Offline controlled English to drawing DNA to cellular pixel creature."""
import argparse
import json
from pathlib import Path
import random

from escher import parts, pixels
from mendel import drawing, escher, illustration
from .escher_marks import DIR, perform, subtree
from .escher_school import dump, offline
from .cajal_school import digest

HOME=DIR.parent/"parts_lab"
EXAMPLES={
    "lantern":"A long sage body with five segments, two legs per segment, two wings on segment 2, a rust head, two eyes and two antennae.",
    "comet":"An oval ash body with two fins, a forked tail, one eye and six honey spots.",
    "coral":"A round rust body with eight arms and two eyes.",
    "glider":"A honey body with four segments, two wings on segment 1, two legs on segment 4, a forked tail, a head and one eye.",
    "reed":"A long honey body with eight segments, two short legs per segment, a sage head, two eyes, two horns and a tail.",
    "fern":"A round sage body with four wings, four long legs, two eyes and two antennae."
}


def target(a,b):
    # Index the four wet neighbours clockwise from north. No model sees the reference in drawing.
    neighbours=a.bit_count()+b.bit_count()
    if not neighbours: return 0
    if neighbours==1: return 1
    return 2 if a&1 or b&2 else 3


def pigment(seed):
    board=escher.grow(escher.pigment(seed))
    rng=random.Random(seed)
    cells=[(a,b,target(a,b)) for a in range(4) for b in range(4)]
    lessons=[t for _ in range(18) for t in rng.sample(cells,len(cells))]
    exam=[row[:2] for row in cells]
    taught,frozen=offline(board,[dict(lessons=lessons,exam=exam),dict(lessons=lessons,freeze=True,exam=exam)])
    again,=offline(board,[dict(saved=taught["state"],exam=exam)])
    assert again["state"]==taught["state"] and again["actions"]==taught["actions"]
    def score(run):
        return sum(t[-1]==a for t,a in zip(cells,run["actions"],strict=True))
    if score(again)!=16:
        raise ValueError("Pigment failed its local exam")
    return taught["state"],score(frozen)


def train(seed):
    state,baseline=pigment(seed)
    return dict(seed=seed,grammar=digest(parts.RULES),reader=parts.train(seed),
                pigment=state,frozen_correct=baseline)


def spread(pupil,layers,cut=None):
    board=escher.grow(escher.pigment(pupil["seed"]))
    result,=offline(board,[dict(saved=pupil["pigment"],plates=layers,cut=cut or {})])
    if result["state"]!=pupil["pigment"]:
        raise ValueError("Pigment exam changed memory")
    return result["layers"]


def render(pupil,card,fit=True):
    pen=json.loads((DIR/"11.json").read_bytes())
    commands=drawing.expand(card)
    marks=perform(pen,commands)
    if fit:
        commands=pixels.fit(card,commands,marks)
    entries,layers=pixels.raster(commands,marks)
    results=spread(pupil,layers)
    return entries,results


def audit(card,plan,entries,results,board):
    """Count pixels that would differ if just this instance were omitted."""
    start=0
    for m in sorted(plan["mounts"],key=lambda m:m["layer"]):
        size=len(drawing.expand(subtree(card,m["form"])))
        end=start+size
        m["strokes"]=[start,end]
        without=pixels.composite(entries[:start]+entries[end:],results)
        m["visible_delta"]=sum(a!=b for a,b in zip(board,without,strict=True))
        if not m["visible_delta"]:
            raise ValueError(f'Hidden {m["part"]}. Change its mount or use fewer parts.')
        start=end
    if start!=len(entries):
        raise ValueError("Unaccounted strokes")


def make(text,items,pupil,out):
    card,plan=illustration.compile_card(items)
    entries,results=render(pupil,card)
    board=pixels.composite(entries,results)
    audit(card,plan,entries,results,board)
    out.mkdir(parents=True,exist_ok=True)
    dump(out/"anatomy.json",dict(description=text,items=items,**plan))
    dump(out/"drawing.json",card)
    dump(out/"receipt.json",dict(seed=pupil["seed"],reader=digest(pupil["reader"]),
        pigment=digest(pupil["pigment"]),pen=digest(json.loads((DIR/"11.json").read_bytes())),
        strokes=len(entries),layers=len(results),ticks=max((len(r["history"])-1 for r in results),default=0),
        pixels=sum(c is not None for c in board),drawing=digest(card),image=digest(board)))
    save_image(out,board)
    pixels.replay(out/"growth.png",entries,results)
    return board,entries,results


def save_image(out,board):
    pixels.png(out/"sprite.png",pixels.rows(board))
    pixels.png(out/"preview.png",[[c or pixels.PAPER for c in row] for row in pixels.rows(board)],6)
    (out/"card.svg").write_text(pixels.card(board),encoding="utf8",newline="\n")


def build(pupil,examples,out):
    if digest(parts.RULES)!=pupil["grammar"]:
        raise ValueError("Grammar and pupil differ")
    plans=parts.parse(list(examples.values()),pupil["reader"])
    boards=[]
    for (name,text),items in zip(examples.items(),plans,strict=True):
        board,entries,results=make(text,items,pupil,out/name)
        boards.append(board)
        print(name,len(entries),len(results),flush=True)
        if name=="comet":
            stages=[pixels.composite(entries,results,t) for t in [0,4,10,None]]
            pixels.png(out/"growth.png",pixels.gallery(stages),4)
    if len(boards)>1:
        pixels.png(out/"gallery.png",pixels.gallery(boards),4)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("description",nargs="?")
    parser.add_argument("--dna",type=Path,help="Replay fitted drawing.json without reading a description")
    parser.add_argument("--out",type=Path,default=Path("escher-output"))
    parser.add_argument("--school",action="store_true",help="Rebuild the parser and pigment checkpoint")
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.school:
        pupil=train(11)
        dump(args.out/"school.json",pupil)
    else:
        pupil=json.loads((HOME/"school.json").read_bytes())
    try:
        if args.dna:
            if args.description: parser.error("Choose a description or --dna")
            entries,results=render(pupil,json.loads(args.dna.read_bytes()),fit=False)
            save_image(args.out,pixels.composite(entries,results))
            pixels.replay(args.out/"growth.png",entries,results)
        else:
            build(pupil,EXAMPLES if args.description is None else {"creature":args.description},args.out)
    except ValueError as exc:
        parser.error(str(exc))
