"""Expose the single-probe limit and test one additional paired action."""
import sys
from itertools import combinations
from pathlib import Path
from .causal_dream import mendel, offline, save, SEEDS


def duel(seed):
    board=mendel.grow(mendel.paired(seed))
    worlds=[dict(gate=g,receiver=i,parents=[-1]*4,lags=[1]*4)
            for i in range(4) for g in ("any","parity")]
    before=offline(board,[dict(world=w,mode="active",backgrounds=[0]*4) for w in worlds])
    after=offline(board,[dict(world=w,saved=m["saved"],mode="pair")
                         for w,m in zip(worlds,before)])
    jobs=[]
    for j,(w,a) in enumerate(zip(worlds,after)):
        if j%2:
            assert before[j-1]==before[j] and after[j-1]["ports"]==a["ports"]
        free=w["receiver"]
        parents=[i for i in range(4) if i!=free]
        assert set(a["ports"])<=set(parents)
        tests=[pair for pair in combinations(parents,2) if set(pair)!=set(a["ports"])]
        tests.append(parents)
        qs=[dict(steps=1,background=0,clamps=[None if i==free else int(i in group) for i in range(4)])
            for group in tests]
        jobs.extend([dict(saved=r["saved"],questions=qs,cut={"single":cut})
                     for r,cut in [(before[j],False),(a,False),(a,True)]])
    pred=offline(board,jobs,True)
    result=[]
    for j,w in enumerate(worlds):
        guess=[[r[0][w["receiver"]] for r in p] for p in pred[3*j:3*j+3]]
        truth=[int(w["gate"]=="any")]*2+[1]
        assert guess[0]==guess[2]
        result.append(dict(world=w,log=before[j]["log"],probe=after[j],questions=jobs[3*j]["questions"],
                           before=guess[0],after=guess[1],cut=guess[2],truth=truth))
    for mode in ("before","after","cut"):
        print(seed,mode,sum(x[mode][i]==x["truth"][i] for x in result for i in range(2)),
              "of 16 held-out doubles,",sum(x[mode][-1]==1 for x in result),"of 8 triples")
    return result


if __name__=="__main__":
    save(Path(sys.argv[1])/"pairs.json",{s:duel(s) for s in SEEDS})
