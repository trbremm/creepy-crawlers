"""Diagnostic only. Scale the contribution from rehearsal at each prefix position."""
import json,gzip
import numpy as np
from .oriented_rehearsal import ROOT,SOURCE,SEEDS,ORDERS,Chain,Opposed,identify,save,oriented_rehearsal,N

folder=ROOT/"frankenbolt-opposed-rehearsal"


def probe(board,record,events):
    base=Chain(board)
    for e in events:base.experience(e)
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    for i in ORDERS[record["order"]]:base.rehearse(cues[i])
    bank=np.array([base.source.read(c) for c in cues])
    base.start(cues[0])
    for _ in range(3):base.advance()
    h=Opposed(board)
    h.transplant(base)
    h.trace=base.trace.copy()
    for _ in range(N):
        trace=h.trace.copy()
        k,_,_=h.step("imagined")
        h.write_face(trace,k,-1)

    class Probe(Opposed):
        def project(self,trace,mode="overlap",sign=1):
            combined,w=super().project(trace)
            taught,_=super().project(trace,"taught")
            return taught+self.factor*(combined-taught),w*self.factor

    p=Probe(board)
    p.transplant(h)
    def score(factors):
        p.start(cues[0])
        text=""
        weights=[]
        for p.factor in factors:
            _,v,w=p.step()
            text+="ABCD?"[identify(v,bank)]
            weights.append(w)
        return dict(text=text,weights=weights)
    baseline=score([1]*3)
    assert baseline["text"]==record["arms"]["overlap"]["prefix"]
    only=[score([int(i==j) for i in range(3)])["text"] for j in range(3)]
    def first(stage):
        for i in range(101):
            trial=score([i/100 if stage is None or j==stage else 0 for j in range(3)])
            if trial["text"][-1]!="D":return dict(percent=i,**trial)
    return dict(seed=record["seed"],window=record["window"],order=record["order"],
                baseline=baseline,only=only,first=first(None),alone=[first(j) for j in range(3)])


if __name__=="__main__":
    board=oriented_rehearsal.grow(json.loads((folder/"genome.json").read_bytes()))
    results=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        for r in json.loads((folder/f"{seed}.json").read_bytes()):
            if r["original"] and not r["arms"]["overlap"]["d"]:
                i=r["window"]
                results.append(probe(board,r,events[i:i+4]))
    print(results)
    path=folder/"misses.json"
    if path.exists():assert results==json.loads(path.read_bytes())
    else:save(path,results)
