"""Audit hidden graphs, response times, cuts and a non-identifiability test."""
from pathlib import Path
import json
import sys
from .causal_dream import mendel, offline, save, SEEDS, questions, totals, truth


def read(out,name):
    return json.loads((out/(name+".json")).read_text())


def certify(out,seed):
    data=read(out,"worlds")
    worlds=data["worlds"]
    one=read(out,f"first-{seed}-contacts")
    board=mendel.grow(one["gene"])
    bg=[r["base"] for r in one["active"][0]["log"]]
    for name in ("first","lag"):
        worlds2=worlds if name=="first" else read(out,"lag-worlds")["worlds"]
        records=read(out,f"{name}-{seed}-contacts")
        rows=records["active" if name=="first" else "two"]
        for w,r in zip(worlds2,rows,strict=True):
            for d,bank in enumerate(r["saved"]["weights"],1):
                for i,row in enumerate(bank):
                    for j,v in enumerate(row):
                        assert abs(v-int(w["parents"][i]==j and w["lags"][i]==d))<1e-8
    audit={}
    for mode in ("cycle","noFatigue"):
        jobs=[dict(saved=one["passive"]["saved"],world=w,mode=mode,backgrounds=bg,
                   cut=dict(noFatigue=mode=="noFatigue")) for w in worlds]
        trained=offline(board,jobs)
        predictions=offline(board,[dict(saved=r["saved"],questions=questions()) for r in trained],True)
        audit[mode]=totals(predictions,worlds,questions())
    audit["orders"]=len({tuple(t["port"] for t in r["log"]) for r in one["active"]})
    # Two equal-latency paths from A to C. A alone cannot distinguish them.
    twins=[dict(parents=[-1,0,1,2],lags=[1,1,1,1]),dict(parents=[-1,0,0,2],lags=[1,1,2,1])]
    delayed=mendel.grow(mendel.write(seed,2))
    passive=offline(delayed,[dict(world=w,mode="passive",backgrounds=bg) for w in twins])
    assert passive[0]==passive[1]
    active=offline(delayed,[dict(saved=passive[0]["saved"],world=w,mode="active",backgrounds=bg*2)
                            for w in twins])
    qs=[dict(background=0,steps=4,clamps=[1,b,None,None]) for b in (None,0)]
    reports=offline(delayed,[dict(saved=r["saved"],questions=qs) for r in [*active,passive[0]]],True)
    assert reports[0][0]==reports[1][0] and reports[0][1]!=reports[1][1]
    for w,resp in zip(twins,reports):
        assert resp==[truth(w,q) for q in qs]
    audit["twins"]=dict(worlds=twins,questions=qs,reports=reports,probes=active,passive=passive[0])
    # Deliberately break the one-parent family. The actual worlds are
    # identical under every low-background single tap, including on D.
    nonlinear=[dict(parents=[-1]*4,lags=[1]*4,gate=g) for g in ("any","parity")]
    same=offline(board,[dict(world=w,mode="active",backgrounds=[0]*4) for w in nonlinear])
    assert same[0]==same[1]
    double=dict(background=0,steps=1,clamps=[1,1,0,None])
    predictions=offline(board,[dict(saved=r["saved"],questions=[double]) for r in same],True)
    assert predictions[0]==predictions[1]
    audit["limit"]=dict(question=double,guess=[p[0][0][3] for p in predictions],
                        observed=[int(any([1,1,0])),(1+1+0)%2])
    print(seed,audit["orders"],audit["cycle"]["exact"],audit["noFatigue"]["exact"],audit["limit"])
    save(out/f"audit-{seed}.json",audit)


if __name__=="__main__":
    for seed in SEEDS:
        certify(Path(sys.argv[1]),seed)
