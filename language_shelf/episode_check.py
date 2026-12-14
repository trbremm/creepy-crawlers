"""Run from the root with python -m language_shelf.episode_check."""
from collections import defaultdict
from itertools import permutations, product
from pathlib import Path
import json
from volumes import artifacts, genome, genome_orient as frame
from .clause import NAMES, BASE
from .episodes import Hive, develop, inputs
from .episode_classes import classes, MOTH
from .reference import ROOT, address

FOLDER = ROOT.with_name("pursuits")
MODELS = json.loads(ROOT.read_text())
PAIRS = list(permutations(range(3), 2))


def archive():
    d = develop()
    events = [("new",0,BASE), ("",0,"","100"), ("stop",0), ("new",1,MOTH),
              ("resume",0), ("stop",0), ("new",2,BASE), ("stop",0)]
    rows = [inputs(*e) for e in events]
    ports = {k:dict(default=v, at={str(i):row[k] for i,row in enumerate(rows[1:],1)})
             for k,v in rows[0].items()}
    checks = [dict(tick=i,port=k,equals=v) for i,k,v in [
        (1,"answer",0),(6,"answer",-1),(6,"matches",2),(1,"b0_active",0),(2,"b0_support",1),(3,"shared",1),(4,"b0_active",1),
        (5,"b0_active",0),(6,"b2_support",0),(7,"b2_active",1)]]
    d["cases"].append(dict(name="return", inputs=ports, ticks=len(events), checks=checks))
    artifact = artifacts.build(d)
    if not FOLDER.exists():
        genome.save_growth(FOLDER, dict(genome=dict(size=3), entry="episodes"), d, artifact)
    saved = artifacts.read(FOLDER/"circuit.json")
    assert saved == artifact and artifacts.read(FOLDER/"descriptor.json")==d
    assert develop(**artifacts.read(FOLDER/"genome.json"))["modules"]==d["modules"]
    print(artifacts.verify(saved))
    return saved["payload"]["cases"][0]["program"]


def refer(r, phrase, lanes, earlier, seed="11"):
    # The caller supplies two candidate occurrences and independent order evidence.
    features = [(int(r["focus"]==i), int(earlier==i)) for i in lanes]
    choice = address(MODELS[seed], phrase, features)
    return None if choice is None else lanes[choice]


def clause(pair, passive):
    a,b = map(NAMES.__getitem__, pair)
    return f"The {b} is followed by the {a}." if passive else f"The {a} follows the {b}."


def readers(program):
    # A query arrives after a hungry blank. No reader gets the input transcript.
    groups = defaultdict(lambda: defaultdict(set))
    count = 0
    for first, second, seen, marked, focus, reverse in product(
            PAIRS, PAIRS, range(2), range(2), range(2), range(2)):
        h = Hive(program=program)
        a,b = reverse,1-reverse
        h.tick("new",a,clause(first,reverse),"000" if seen else "111")
        if marked:
            h.tick("mark",a,hunger="111")
        h.tick("stop",a,hunger="111")
        h.tick("new",b,clause(second,not reverse))
        h.tick("resume",(a,b)[focus],hunger="111")
        prev = h.tick(hunger="111")
        r = h.tick(hunger="111")
        assert r["shared"] == (seen and first[0]==second[0])
        assert r[f"b{a}_marked"] == marked
        assert r[f"b{a}_ever"] == seen and r[f"b{b}_ever"]
        for i,pair in [(a,first),(b,second)]:
            assert tuple(r[f"b{i}_{k}"] for k in ("actor","target")) == pair
        history = frozenset([second]+([first] if seen else []))
        hits = [i for i in (a,b) if r[f"b{i}_ever"] and
                (r[f"b{i}_actor"],r[f"b{i}_target"])==(0,1)]
        assert r["matches"]==len(hits) and r["answer"]==(hits[0] if len(hits)==1 else -1)
        actor = frozenset(x for x,y in history)
        target = frozenset(y for x,y in history)
        now = tuple(r[f"b{i}_active"] for i in (a,b))
        pair_now = (first,second)[focus]
        # Include the focused relation even for weaker history readers.
        views = dict(activity=now, tick=(now,tuple(prev[f"b{i}_active"] for i in (a,b))),
                     global_ever=(pair_now,bool(history)), participant=(pair_now,actor,target),
                     relationship=(pair_now,history), connection=focus,
                     episode=tuple(r[f"b{i}_{k}"] for i in (a,b)
                                   for k in ("actor","target","ever","marked"))+(focus,))
        after = h.tick("stop",a)
        survives = after[f"b{b}_active"]
        assert survives == focus
        for name, view in views.items():
            groups[name][view].add((int((0,1) in history),marked,survives))
        count += 1
    # Number of distinct received messages requiring conflicting answers per question.
    collisions = {name:[sum(len({y[j] for y in answers})>1 for answers in g.values())
                        for j in range(3)] for name,g in groups.items()}
    assert collisions["episode"]==[0,0,0] and collisions["relationship"][0]==0
    assert collisions["participant"] == collisions["relationship"] == [0,66,36]
    return dict(rows=count, messages={k:len(v) for k,v in groups.items()}, collisions=collisions)


def triples(program):
    buckets = defaultdict(dict)
    for events in product(PAIRS, repeat=3):
        hive = Hive(program=program)
        for i,pair in enumerate(events):
            r = hive.tick("new",i,clause(pair,False))
        r = hive.tick(hunger="111")
        edges = [(r[f"b{i}_actor"], r[f"b{i}_target"]) for i in range(3) if r[f"b{i}_ever"]]
        assert tuple(edges)==events
        key = (edges[r["focus"]], frozenset(a for a,b in edges), frozenset(b for a,b in edges))
        buckets[key].setdefault((0,1) in edges, events)
    clashes = [v for v in buckets.values() if len(v)>1]
    return dict(rows=216, messages=len(buckets), conflicts=len(clashes),
                witness=[clashes[0][bit] for bit in (False,True)])


def twins(program):
    counts = dict.fromkeys(MODELS,0)
    for pair, order, delay, old, progress in product(PAIRS, range(2), (1,17,101), range(2),range(2)):
        a,b = order,1-order
        h = Hive(program=program)
        for i in (a,b):
            h.tick("new",i,clause(pair,i))
            if progress:
                h.tick("mark",i)
        assert h.tick(query=pair)["matches"]==2
        h.tick("resume", (a,b)[old])
        for _ in range(delay):
            r = h.tick(hunger="111")
        assert r["shared"] and r[f"b{a}_marked"]==r[f"b{b}_marked"]==progress
        for seed in counts:
            for lanes in ((a,b),(b,a)):
                for phrase, want in [("The beetle no longer follows it.", (a,b)[old]),
                                     ("the other one",(b,a)[old]),("the earlier one",a)]:
                    assert refer(r,phrase,lanes,a,seed)==want
                    counts[seed]+=1
        assert h.tick("stop",a)[f"b{b}_active"] == old
    for seed in counts:
        assert refer(dict(focus=2),"it",(0,1),0,seed) is None
    return counts


def swaps():
    import torch
    from transformer_shelf.radial import radial
    torch.set_num_threads(1)
    cube = torch.tensor(list(product(range(2), repeat=3)))
    truth = [int((x,y)[i]) for i,x,y in cube]
    for seed in MODELS:
        assert radial("branch",int(seed)).bits(cube).tolist()==truth
    start = frame.grow(frame.Gene())
    rows = []
    for (i,x,y),want in zip(cube.tolist(),truth):
        pose = start.tick({(frame.NE,frame.SE)[i]:1})[1]
        field = {frame.NW:x,frame.SW:y}
        got = sum(pose.tick(field)[0])
        lost = sum(pose.tick(field,clamp=start.tips)[0])
        assert got==want and lost==0
        h = Hive()
        for lane,bit in enumerate((x,y)):
            h.tick("new",lane,BASE)
            if bit:
                h.tick("mark",lane)
        r = h.tick("resume",i)
        lane = refer(r,"it",(0,1),0)
        assert r[f"b{lane}_marked"]==got
        erased = h.tick("forget",i)
        assert erased["answer"]==1-i
        assert not erased[f"b{i}_valid"] and not erased[f"b{i}_marked"]
        assert erased[f"b{1-i}_marked"]==(y,x)[i]
        rows.append([i,x,y,got,lost])
    return rows


if __name__ == "__main__":
    program = archive()
    report = dict(steps=len(program["steps"]), classes=classes(), readers=readers(program),
                  triples=triples(program), references=twins(program), swaps=swaps())
    print(json.dumps(report,indent=2))
    Path(__file__).with_name("episode_results.json").write_text(json.dumps(report,indent=2)+"\n")
