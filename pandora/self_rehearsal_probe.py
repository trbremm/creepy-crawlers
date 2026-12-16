"""Compare recovered keys against identical targets before and after the eight writes."""
import json,gzip
import numpy as np
from .self_rehearsal import ROOT,SOURCE,SEEDS,ORDERS,N,Chain,self_rehearsal,mean_error,save

folder=ROOT/"frankenbolt-self-rehearsal"


def probe(board,events,j):
    h=Chain(board)
    for event in events:h.experience(event)
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    for i in ORDERS[j]:h.rehearse(cues[i])
    h.start(cues[0])
    a=h.trace.copy()
    for _ in range(3):h.advance()
    d=h.trace.copy()
    frozen=h.links.copy()
    target=np.array([h.advance(learn=True)[0] for _ in range(N)])
    def measure():
        h.trace=d+.1*a
        keys=np.array([h.advance()[0] for _ in range(N)])
        return dict(error=mean_error(keys,target),first=float(np.linalg.norm(keys[0]-target[0])))
    after=measure()
    h.links[:]=frozen
    before=measure()
    return dict(before=before,after=after)


def main():
    board=self_rehearsal.grow(json.loads((folder/"genome.json").read_bytes()))
    results=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        for r in json.loads((folder/f"{seed}.json").read_bytes()):
            if not r["correct"]:continue
            i=r["window"]
            scores=probe(board,events[i:i+4],r["order"])
            assert scores["after"]["error"]==r["arms"]["eight"]["disturbed_own"]
            results.append(dict(seed=seed,window=i,order=r["order"],**scores))
    for k in ("first","error"):
        print(k,sum(x["after"][k]<x["before"][k] for x in results),
              [float(np.median([x[arm][k] for x in results])) for arm in ("before","after")])
    path=folder/"matched.json"
    if path.exists():assert results==json.loads(path.read_bytes())
    else:save(path,results)


if __name__=="__main__":main()
