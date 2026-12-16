"""Audit carried patterns against a cut on exactly the same history."""
import json
from pathlib import Path
import numpy as np

home=Path(__file__).parent
def read(name):
    return json.loads((home/"recursive"/(name+".json")).read_bytes())


def audit(task,bank):
    motion=task=="motion"
    x=bank["fresh" if motion else "memory"]
    y=bank["fresh" if motion else "changed"]
    held=[np.delete(y,i,axis=0)[...,:2].mean(axis=(0,3)).ravel()*30 for i in range(len(x))]
    counts=dict(won=0,lost=0,tied=0,new_kept=0,new_survived=0,survived_better=0)
    example=None
    for r in read(task+"-traces"):
        fold=r["fold"]
        judge=x[fold].reshape(-1,3)[:,:2].mean(axis=1)
        exam=held[fold]
        path=r["prefix"].copy()
        events=r["recursive"]
        for t,e in enumerate(events):
            p,s=e["p"],e["short"]
            assert p not in path and s not in path
            assert e["winner"]==min(path+[p],key=judge.__getitem__)
            if p!=s:
                assert t>=2 and e["depth"]>=3
                delta=exam[e["winner"]]-exam[min(path+[s],key=judge.__getitem__)]
                counts["won" if delta < -1e-10 else "lost" if delta>1e-10 else "tied"]+=1
                if e["novel"] and e["winner"]==p:
                    counts["new_kept"]+=1
                    if events[-1]["winner"]==p:
                        counts["new_survived"]+=1
                        if delta < -1e-10:
                            counts["survived_better"]+=1
                            if example is None and t<7 and e["depth"]>=4 and r["draw"]==0:
                                example=dict(line=r["line"],fold=fold,draw=r["draw"],round=t+1,
                                    path=path+[p],cut=s,actual=float(exam[p]),alternative=float(exam[s]),
                                    before=float(exam[min(path,key=judge.__getitem__)]),change=float(delta))
            path.append(p)
    result=read("results")[task]
    assert sum(counts[k] for k in ("won","lost","tied"))==result["deep"]
    return dict(counts=counts,example=example)


if __name__=="__main__":
    with np.load(home/"neighbour-responses.npz") as bank:
        for task in ("motion","memory"):
            print(task,audit(task,bank))
