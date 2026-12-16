"""Exact paired sixth-slot comparison. Only design losses reach the selector."""
from math import comb
import sys
import numpy as np
from mendel.horizon_branch import branches
from .horizon_transfer import HOME, OUT, read, save


def uniform(order):
    # The first sampled cell in design order wins. Founder is always present.
    n = len(order)-1
    weights = {}
    for i,cell in enumerate(order):
        if cell == (0,0):
            weights[cell] = comb(n-i,5)
            break
        weights[cell] = comb(n-i-1,4)
    assert sum(weights.values()) == comb(n,5)
    return weights


def freeze(design):
    folds = []
    for world in design:
        loss = world[:,:,:2].mean(axis=-1)
        def choose(cells):
            return min(cells,key=lambda c:(loss[c],c))
        paths = []
        for prefix,original,reserved in branches(loss.shape,choose):
            assert len(set(prefix+[original])) == len(set(prefix+[reserved])) == 6
            paths.append(dict(first_five=prefix, sixth=[original,reserved],
                              chosen=[choose(prefix+[c]) for c in (original,reserved)]))
        weights = uniform(sorted(np.ndindex(loss.shape),key=lambda c:(loss[c],c)))
        folds.append(dict(paths=paths,uniform=list(weights.items())))
    return folds


def tally(delta):
    return [int((delta < -1e-12).sum()),int((abs(delta)<=1e-12).sum()),int((delta>1e-12).sum())]


def exam(folds,table,design):
    errors = table[:,:,:,:2]*.03
    def score(cell):
        return errors[:,cell[0],cell[1]]
    pairs, flat, details, prefixes = [],[],[],[]
    for fold,world in zip(folds,design,strict=True):
        losses = world[:,:,:2].mean(axis=-1)
        prefixes.append(np.mean([score(min(path["first_five"],key=lambda c:(losses[tuple(c)],c)))
                                 for path in fold["paths"]],axis=0))
        p = np.array([[score(c) for c in path["chosen"]] for path in fold["paths"]])
        pairs.append(p)
        weights = fold["uniform"]
        flat.append(np.average([score(c) for c,w in weights],weights=[w for c,w in weights],axis=0))
        details.append(tally((p[:,1]-p[:,0]).mean(axis=(1,2))))
    p = np.array(pairs)
    old,new = p.mean(axis=(0,1))
    arms = dict(founder=score((0,0)), five=np.mean(prefixes,axis=0),
                staged=old,reserved=new,uniform=np.mean(flat,axis=0))
    delta = (new-old).mean(axis=1)
    return dict(means={k:float(v.mean()) for k,v in arms.items()},
                components={k:v.mean(axis=0).tolist() for k,v in arms.items()},
                per_world={k:v.mean(axis=1).tolist() for k,v in arms.items()},
                change=delta.tolist(), world_wtl=tally(delta),
                proposal_wtl=np.sum(details,axis=0).tolist(), by_design=details,
                changed=sum(path["chosen"][0]!=path["chosen"][1] for f in folds for path in f["paths"]),
                distinct_sixth=sum(path["sixth"][0]!=path["sixth"][1] for f in folds for path in f["paths"]))


if __name__ == "__main__":
    verify = "--verify" in sys.argv
    if "--freeze" in sys.argv:
        source = read(HOME/"designers/exams.json")
        choices = {k:freeze(np.asarray(source[s])) for k,s in (("motion","physical"),("memory","memory"))}
        import json
        save("branch-choices",json.loads(json.dumps(choices)),verify)
    else:
        choices = read(OUT/"branch-choices.json")
        source = read(HOME/"designers/exams.json")
        results = {k:exam(f,np.asarray(read(OUT/("branch-"+k+".json"))),
                          np.asarray(source["physical" if k=="motion" else k])) for k,f in choices.items()}
        save("branch-results",results,verify)
        for k,r in results.items():
            print(k,r["means"],r["proposal_wtl"],r["world_wtl"],r["changed"],r["distinct_sixth"])
