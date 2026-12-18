"""Second round. Run python -m pandora.escher_branches OUT after escher_wings."""
import json
from pathlib import Path
import random
import sys
from .escher_wings import SEEDS, ROOT, stretch, worker, save


def attach(out,seed):
    spec=json.loads((out/f"{seed}-memory.json").read_text())
    old=json.loads((ROOT/f"escher/mosaic/{seed}-memory.json").read_text())
    assert old["gene"]==spec["gene"]
    spec["memory"]["bridge"]=old["ink"]
    return spec


def panel(depth,scale,variant):
    # Mixed order inside each sibling pair. The world supplies one
    # surviving row, never the number of segments or their orientations.
    rng=random.Random(3017+depth)
    badge=[]
    rows=[[] for _ in range(7)]
    wanted=[[] for _ in rows]
    witness=[]
    for part in range(2**depth):
        sign=1 if (part+variant)%2==0 else -1
        width=8
        signature=[0]+[rng.randrange(2) for _ in range(7)]+[0]
        if signature==signature[::-1]:
            signature[1]=1-signature[7]
        badge.extend(signature[:-1])
        witness.extend(signature[::sign][:-1])
        for y in range(len(rows)):
            left=1+(y>4)
            right=7-int(y*y/10)
            marks=[int(left<=i<=right and (i in (left,right) or y==0 or
                   (i==2+part%3 and y<4))) for i in range(width+1)]
            rows[y].extend(marks[:-1])
            wanted[y].extend(marks[::sign][:-1])
    return dict(depth=depth,variant=variant,scale=scale,
                frame=dict(badge=badge+[0],witness=stretch(witness+[0],scale),
                           rows=[r+[0] for r in rows],span=len(badge)*scale),
                target=[stretch(r+[0],scale) for r in wanted])


def score(out,seed,base,mixed):
    spec=attach(out,seed)
    jobs=[dict(frames=[r["frame"] for r in base],cut=dict(bridge=True))]
    for depth in (0,1,2,3):
        jobs.append(dict(frames=[r["frame"] for r in mixed],cut=dict(tree=depth,bridge=True)))
    # Withhold orientation. Both inputs to the pair become identical.
    jobs.append(dict(frames=[dict(r["frame"],witness=[0]*(r["frame"]["span"]+1))
                             for r in mixed],cut=dict(tree=3,bridge=True)))
    results=worker(spec,jobs)
    assert worker(spec,[jobs[0],jobs[4]])==[results[0],results[4]]
    save(out/f"{seed}-branches.json",results)
    matches=lambda frames,replies:[c["target"]==r["ink"] for c,r in zip(frames,replies,strict=True)]
    fixed=matches(base,results[0])
    scores=dict(fixed=sum(fixed),pairs=sum(a and b for a,b in zip(fixed[::2],fixed[1::2])),
                depth=[sum(matches(mixed,reply)) for reply in results[1:5]],
                hidden=sum(matches(mixed,results[-1])),
                unresolved=sum(all(not any(row) for row in r["ink"]) for r in results[-1]))
    print(seed,scores,flush=True)
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    base=json.loads((out/"cases.json").read_text())
    mixed=save(out/"mixed.json",[panel(d,s,v) for d in (1,2,3) for s in (1,2) for v in (0,1)])
    save(out/"branches.json",{s:score(out,s,base,mixed) for s in SEEDS})
