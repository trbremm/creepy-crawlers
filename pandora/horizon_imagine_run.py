"""Spend five trials, commit forecasts, spend the selected sixth, audit last."""
from functools import lru_cache
from itertools import combinations
import hashlib
import sys
import numpy as np
from mendel import design_school, horizon_transfer
from volumes.design_school import Junction
from .composition import learn
from .designer import MATERIAL, STRUCT
from .horizon_imagine import archive, forecasts, dna, load
from .horizon_memory import PRIMARY, query, targets, write
from .horizon_trace import address, recall
from .horizon_transfer import HOME, OUT, read, save


def measurements(task,worlds):
    fine = read(HOME/"fine/genome.json")
    slip = read(HOME/"slip/genome.json")

    @lru_cache(None)
    def board(i,j):
        if task=="memory":
            return horizon_transfer.grow(horizon_transfer.edit(fine,(5,1,2,3,4)[i],(6,2,3,4)[j]))
        return design_school.grow(design_school.write(slip,*MATERIAL[i],*STRUCT[j]))

    @lru_cache(None)
    def baseline(i,c):
        case = worlds[c]
        return learn(board(i,0),"local",MATERIAL[i][0],case["drift"],case["motor"],case["seed"])

    def motion(n,i,j):
        errors = []
        for c in (2*n,2*n+1):
            case = worlds[c]
            assert case["traction"]==(2.4,.07)[c%2]
            probes = [(d["h"],m["u"]) for d in case["drift"] for m in case["motor"]]
            base = baseline(i,c)
            y = np.array(case["hidden"])
            net = Junction(board(i,j))
            for p in (0,1,4,5):
                net.experience(*probes[p],y[p]-base[p])
            copy = Junction(board(i,j))
            copy.rest[:] = net.rest
            errors.append(np.sqrt(np.mean([np.sum((base[p]+copy.predict(*probes[p])-y[p])**2)
                                           for p in (2,3,6,7)])))
        return np.array(errors)*1000

    def memory(n,i,j):
        data = worlds[n]["data"]
        tissue = write(board(i,j),data)
        y = targets(data)
        def error(mask):
            return np.sqrt(np.mean(np.sum((query(tissue,data,mask)-y)**2,axis=-1)))
        masks = [(5,)] if n<12 else PRIMARY
        return np.array([error(()),np.mean([error(mask) for mask in masks])])*1000
    return lru_cache(None)(memory if task=="memory" else motion)


def plan(task,measure,shape):
    frozen = read(OUT/"imagine-frozen.json")
    assert frozen["prediction"]==(OUT/"IMAGINE-PREDICTION.md").read_text()
    trace = read(OUT/"trace-frozen.json")[task]["trace"]
    tissue = load(task,dna.grow(frozen["recipe"]),shape[1]-1)
    assert hashlib.sha256(tissue.rest.tobytes()).hexdigest()==frozen["training"][task]["digest"]
    subsets = list(combinations(range(1,shape[0]),3))
    grid = archive(task)
    plans = []
    for n in range(12):
        start = [(0,0)]+[(i,0) for i in subsets[n%len(subsets)]]
        seen = {cell:measure(n,*cell) for cell in start}
        i,_ = min(start,key=lambda c:(seen[c].mean(),c))
        first = 1+n%(shape[1]-1)
        seen[i,first] = measure(n,i,first)
        key = address(seen,dict(first_five=list(seen)))
        base = np.array([seen[i,0],seen[0,0]])
        options = []
        for j in range(1,shape[1]):
            if j==first:
                continue
            assert (i,j) not in seen and (0,j) not in seen
            deltas = forecasts(tissue,grid,i,base,j)
            predictions,actions = {},{}
            for name,change in deltas.items():
                after = base + change
                if i==0:
                    after[0] = after[1]
                predictions[name] = after.tolist()
                actions[name] = int(after[1].mean()<after[0].mean()-1e-12)
            actions.update(continue_best=0,return_founder=1,trace=recall(trace,key))
            options.append(dict(edit=j,predictions=predictions,actions=actions))
        plans.append(dict(prefix=[[a,b,v.tolist()] for (a,b),v in seen.items()],
                          material=i,key=key,options=options))
    assert measure.cache_info().misses==60
    return plans


def run(task,verify):
    shape = {"motion":(6,7),"memory":(5,4)}[task]
    worlds = read(OUT/"imagine-worlds.json")[task]
    measure = measurements(task,worlds)
    plans = plan(task,measure,shape)
    name = "imagine-plan-"+task
    save(name,plans,verify)
    print("Forecasts committed",task,flush=True)
    for n,plan_row in enumerate(read(OUT/(name+".json"))):
        for option in plan_row["options"]:
            i = (plan_row["material"],0)[option["actions"]["imagine"]]
            measure(n,i,option["edit"])
    print("Sixth trials complete",task,flush=True)
    # Only now complete the unchosen branches, uniform comparison and exams.
    table = np.empty((24,*shape,2))
    for i,j in np.ndindex(shape):
        for n in range(24):
            table[n,i,j] = measure(n,i,j)
    assert np.isfinite(table).all()
    save("imagine-scores-"+task,table.tolist(),verify)


if __name__=="__main__":
    run(sys.argv[1],"--verify" in sys.argv)
