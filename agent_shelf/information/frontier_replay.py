"""Replay signed sequences through the frozen volumetric front end."""
from random import Random
import json

from .frontier import bit, circuits, run
from .growth import build, LAYOUTS, WORLDS


def sample(seed, lo, hi):
    rng = Random(seed)
    reader = build(LAYOUTS[0])
    programs = circuits(3)
    wrong = {f:0 for f in programs}
    trials = errors = 0
    for x in WORLDS:
        for _ in range(8):
            reader.reset()
            drives = [rng.uniform(lo,hi)*(1 if x&mask else -1) for mask in (4,2,1)]
            outputs = [reader.step(dict(signal=v))["first"] for v in drives+[0.]]
            heard = [int(y>0) for y in outputs[1:]]
            errors += heard != [bit(x,j) for j in (2,1,0)]
            trials += 1
            for f,(_,gates) in programs.items():
                wrong[f] += run(gates,heard)!=bit(f,x)
    return dict(trials=trials,misheard=errors,parity_errors=wrong[150],
                exact_by_cost=[sum(wrong[f]==0 and c==k for f,(c,_) in programs.items())
                               for k in range(3)])


if __name__=="__main__":
    print(json.dumps({tag:{s:sample(s,*interval) for s in (36,361,362,363)}
                      for tag,interval in [("standard",(.45,.85)),("weak",(.15,.45))]},indent=2))
