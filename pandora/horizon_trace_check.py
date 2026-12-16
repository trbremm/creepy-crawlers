"""Audit one offline proposal decision with fixed equal-weight judging."""
from collections import Counter
import json
import sys
import numpy as np
from mendel.horizon_branch import branches
from .horizon_branch import uniform, tally
from .horizon_trace import TASKS, address, recall
from .horizon_transfer import OUT, read, save


def rotate(trace,steps):
    return {format((int(k,2)+steps)%8,"03b"):v for k,v in trace.items()}


def decisions(key,history,other):
    trace = history["trace"]
    moved = rotate(trace,1)
    assert rotate(moved,-1)==trace
    # A fractional weight is the exact average of the 100 control decisions.
    return dict(empty=0, founder_slot=1, strength=int("1" in key[:2]),
                unconditional=recall(history["overall"],""),
                two=recall(history["two"],key[:2]), trace=recall(trace,key),
                shuffled=sum(recall(t,key) for t in history["shuffled"])/100,
                cross=recall(other["trace"],key), rotated=recall(moved,key))


def propose(world,history,other):
    def rank(cell):
        return world[cell][:2].mean(),cell
    def choose(cells):
        return min(cells,key=rank)
    paths = []
    for prefix,winner,founder in branches(world.shape[:2],choose):
        # Expose only five cells until the explorer commits to a branch.
        seen = {cell:world[cell] for cell in prefix}
        assert winner not in seen and founder not in seen
        key = address(seen,dict(first_five=prefix))
        actions = decisions(key,history,other)
        chosen = [choose(prefix+[cell]) for cell in (winner,founder)]
        paths.append(dict(prefix=prefix, sixth=[winner,founder],key=key,
                          chosen=chosen,actions=actions))
    order = sorted(np.ndindex(world.shape[:2]),key=rank)
    return dict(paths=paths,uniform=list(uniform(order).items()))


def assess(folds,exam):
    def errors(cell):
        return exam[:,cell[0],cell[1],:2]*30
    paths = [p for f in folds for p in f["paths"]]
    old,new = np.array([[errors(cell) for cell in p["chosen"]] for p in paths]).swapaxes(0,1)
    results = {}
    for name in paths[0]["actions"]:
        weights = np.array([p["actions"][name] for p in paths])
        results[name] = (old + weights[:,None,None]*(new-old)).mean(axis=0)
    results["uniform"] = np.mean([np.average([errors(c) for c,w in f["uniform"]],axis=0,
                                             weights=[w for c,w in f["uniform"]]) for f in folds],axis=0)
    results["parent"] = errors((0,0))
    def summarize(x):
        delta = (results["trace"]-x).mean(axis=1)
        return dict(mean=float(x.mean()),components=x.mean(axis=0).tolist(),
                    by_world=x.tolist(),trace_wtl=tally(delta),trace_minus_arm=delta.tolist())
    groups = {}
    for key,n in sorted(Counter(p["key"] for p in paths).items()):
        keep = np.array([p["key"]==key for p in paths])
        diff = (new-old)[keep]
        groups[key] = dict(n=n,by_design=[sum(p["key"]==key for p in f["paths"]) for f in folds],
                           changed=int(np.any(diff!=0,axis=(1,2)).sum()),
                           founder_effect=diff.mean(axis=(0,1)).tolist(),
                           founder_wtl=tally(diff.mean(axis=(1,2))),
                           revisit=next(p["actions"]["trace"] for p in paths if p["key"]==key))
    return dict(scores={k:summarize(x) for k,x in results.items()},groups=groups)


def run(verify):
    histories = read(OUT/"trace-frozen.json")
    results = {}
    for task,other in zip(TASKS,TASKS[::-1]):
        records = read(OUT/("trace-"+task+".json"))
        table = np.array(records["table"])
        assert len(set(records["seeds"]))==len(table)==16
        folds = [propose(w,histories[task],histories[other]) for w in table[:4]]
        save("trace-panels-"+task,json.loads(json.dumps(folds)),verify)
        results[task] = assess(folds,table[4:])
        print(task,results[task]["groups"])
        for name,s in results[task]["scores"].items():
            print(name,round(s["mean"],6),np.round(s["components"],6),s["trace_wtl"])
    save("trace-results",results,verify)


if __name__ == "__main__":
    run("--verify" in sys.argv)
