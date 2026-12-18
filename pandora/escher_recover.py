"""Rescore hidden-root cases with the second search objective."""
from pathlib import Path
import sys
import json
from .escher_time import (ROOT,SEEDS,ORDERS,SHAPES,escher,worker,trace,films,save)


def audit(seed,out):
    info=json.loads((ROOT/f"escher/wings/{seed}-memory.json").read_bytes())
    board=escher.grow(info["gene"])
    escher.say_back(board)
    memory={k:info["memory"][k] for k in ("axis","mark")}
    rank=json.loads((out/f"{seed}-rank.json").read_bytes())
    jobs=[dict(shape=s,cut=dict(hidden=True,resolve=True),films=films(s)) for s in SHAPES]
    results=worker(board,memory,rank,jobs)
    hits=ceiling=0
    for shape,runs in zip(SHAPES,results,strict=True):
        hits+=sum(x["path"]==trace(shape,b) for x,b in zip(runs,ORDERS,strict=True))
        eyes=[movie[1:] for movie in films(shape)]
        ceiling+=sum(eyes.count(x)==1 for x in eyes)
        for x in runs:
            del x["path"]
    print(seed,hits,ceiling,flush=True)
    return dict(correct=hits,ceiling=ceiling,cases=results)


if __name__=="__main__":
    out=Path(sys.argv[1])
    save(out/"recover.json",{s:audit(s,out) for s in SEEDS})
