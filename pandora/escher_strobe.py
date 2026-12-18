"""Unseen loop heights under a slower shutter. python -m pandora.escher_strobe DIR"""
from .escher_time import (ROOT,ORDERS,SEEDS,escher,worker,trace,films,fixed,save,
                          product,json,sys,Path)

MODES={"recursive":{"resolve":True},"worst":{},"one":{"greedy":True},
       "nearest":{"near":True,"greedy":True},"rule":{"resolve":True,"rule":True}}


def trial(seed,out):
    info=json.loads((ROOT/f"escher/wings/{seed}-memory.json").read_bytes())
    board=escher.grow(info["gene"])
    escher.say_back(board)
    memory={k:info["memory"][k] for k in ("axis","mark")}
    rank=json.loads((out/f"{seed}-rank.json").read_bytes())
    jobs=[]
    scores={k:0 for k in [*MODES,"fixed","ceiling"]}
    shapes=list(product((4,6,7),repeat=3))
    for shape in shapes:
        data=films(shape)
        short=[[r[::5] for r in movie] for movie in data]
        scores["fixed"]+=fixed(short,0)
        scores["ceiling"]+=sum(short.count(x)==1 for x in short)
        for cut in MODES.values():
            jobs.append(dict(shape=shape,cut=dict(cut,strobe=True),films=data))
    results=worker(board,memory,rank,jobs)
    assert worker(board,memory,rank,jobs[:1])==results[:1]
    cases=[]
    it=iter(results)
    for shape in shapes:
        records={}
        for label in MODES:
            runs=next(it)
            scores[label]+=sum(x["path"]==trace(shape,b) for x,b in zip(runs,ORDERS,strict=True))
            assert all(a["t"]%5==0 for x in runs for a in x["log"])
            records[label]=[{k:v for k,v in x.items() if k!="path"} for x in runs]
        assert records["rule"]==records["recursive"]
        cases.append(dict(shape=shape,records=records))
    save(out/f"{seed}-strobe.json",cases)
    print(seed,scores,flush=True)
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    save(out/"strobe.json",{s:trial(s,out) for s in SEEDS})
