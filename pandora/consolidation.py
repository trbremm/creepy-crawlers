"""Learn on shared old experiences, clear fast state, then test on fresh worlds."""
import hashlib
import json
import sys
import numpy as np
from mendel import consolidation as dna
from volumes.consolidation import Consolidator
from .consolidation_trials import prefix,menu
from .horizon_imagine import load
from .horizon_transfer import read,save,OUT
from .horizon_branch import tally

MODES = ("frozen","immediate","elastic","repeat","confirm")


def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()


def rebuild(net,board):
    clone = Consolidator(board,net.count,net.rest,net.mode)
    clone.restore(json.loads(json.dumps(net.state(),allow_nan=False)))
    np.testing.assert_array_equal(net.elastic,clone.elastic)
    np.testing.assert_array_equal(net.rest,clone.rest)
    return clone


def step(net,n,shape,trial,update,force=None):
    if update:
        net.advance()
    m,k = shape
    seen = {c:trial(*c) for c in prefix(n,m)}
    i,_ = min(seen,key=lambda c:(seen[c].mean(),c))
    first,options = menu(n,i,k)
    seen[i,first] = trial(i,first)
    base = np.array([seen[i,0],seen[0,0]])
    predictions = np.array([net.predict(i,base,j)[s] for j,s in options])
    bare = np.array([(base+net.imagine(i,base,j))[s] for j,s in options])
    pick = int(predictions.mean(axis=1).argmin()) if force is None else force
    j,s = options[pick]
    cell = (i,0)[s],j
    assert cell not in seen and len(seen)==5
    actual = seen[cell] = trial(*cell)
    before = net.predict(i,base,j)
    old = digest(net.rest)
    events = net.observe(i,base,j,s,actual) if update else []
    after = net.predict(i,base,j)
    np.testing.assert_allclose(before[1-s],after[1-s],rtol=0,atol=1e-10)
    if update and net.mode in ("confirm","elastic","repeat"):
        assert (old!=digest(net.rest))==any(e["transfer"] for e in events)
    child = min(seen,key=lambda c:(seen[c].mean(),c))
    return dict(material=i,options=[list(c) for c in options],pick=pick,
                bare_pick=int(bare.mean(axis=1).argmin()),predictions=predictions.tolist(),
                bare=bare.tolist(),seen=[[a,b,v.tolist()] for (a,b),v in seen.items()],
                events=events,child=list(child),rest=digest(net.rest),pending=len(net.pending))


def setup(task):
    frozen = read(OUT/"imagine-frozen.json")
    recipe = dna.recipe(frozen["recipe"])
    board = dna.grow(recipe)
    shape = (6,7) if task=="motion" else (5,4)
    start = load(task,board,shape[1]-1).rest
    assert digest(start)==frozen["training"][task]["digest"]
    return recipe,board,shape,start


def train(task,verify):
    recipe,board,shape,start = setup(task)
    worlds = np.concatenate([np.array(read(OUT/(name+"-scores-"+task+".json")))[:12]
                             for name in ("imagine","surprise")])
    paths,states = {},{}
    for policy in (*MODES,"matched_repeat","matched_immediate"):
        mode = policy.removeprefix("matched_")
        net = Consolidator(board,shape[1]-1,start,mode)
        rows = []
        for t,world in enumerate(worlds):
            forced = paths["confirm"][t]["pick"] if mode!=policy else None
            rows.append(step(net,t%12,shape,lambda i,j:world[i,j],True,forced))
            if t==11:
                net = rebuild(net,board)
        paths[policy] = rows
        states[policy] = net.rest.copy()
        net.advance(10)
        assert not net.pending and not net.elastic.any()
        np.testing.assert_array_equal(net.rest,states[policy])
    np.testing.assert_array_equal(states["elastic"],start)
    with np.load(OUT/f"surprise-{task}-final.npz") as reference:
        np.testing.assert_array_equal(states["immediate"],reference["rest"])
    checkpoint = OUT/f"confirm-{task}.npz"
    if not verify:
        with checkpoint.open("xb") as f:
            np.savez_compressed(f,**{k:v for k,v in states.items() if k not in ("elastic","frozen")})
    with np.load(checkpoint) as check:
        for key in check.files:
            np.testing.assert_array_equal(check[key],states[key])
    save("confirm-history-"+task,dict(recipe=recipe,rows=paths,
         rule=(OUT/"CONSOLIDATION-PREDICTION.md").read_text()),verify)


def assess(task,verify):
    recipe,board,shape,start = setup(task)
    history = read(OUT/f"confirm-history-{task}.json")
    assert recipe==history["recipe"] and history["rule"]==(OUT/"CONSOLIDATION-PREDICTION.md").read_text()
    trials = read(OUT/f"confirm-trials-{task}.json")
    assert len(trials)==12
    paths = {}
    with np.load(OUT/f"confirm-{task}.npz") as archive:
        for stage,online in (("rested",False),("online",True)):
            paths[stage] = {}
            for policy in history["rows"]:
                if online and policy not in MODES:
                    continue
                rest = archive[policy] if policy in archive else start
                assert digest(rest)==history["rows"][policy][-1]["rest"]
                net = Consolidator(board,shape[1]-1,rest,policy.removeprefix("matched_"))
                rows = []
                for n,trial in enumerate(trials):
                    data = {(a,b):np.array(v) for a,b,v,_ in trial}
                    calls = []
                    def observe(i,j):
                        calls.append((i,j))
                        assert len(calls)<=6
                        return data[i,j]
                    row = step(net,n,shape,observe,online)
                    assert len(set(calls))==6
                    rows.append(row)
                    if n==5:
                        net = rebuild(net,board)
                paths[stage][policy] = rows
    save("confirm-stream-"+task,paths,verify)
    return score(paths,trials)


def score(paths,trials):
    report = {}
    for stage,policies in paths.items():
        stats = {}
        for policy,rows in policies.items():
            mse,exam = [],[]
            for r,trial in zip(rows,trials,strict=True):
                data = {(a,b):np.array(v) for a,b,v,_ in trial}
                hold = {(a,b):v for a,b,_,v in trial}
                truth = np.array([data[(r["material"],0)[s],j] for j,s in r["options"]])
                mse.append(float(np.mean((truth-r["predictions"])**2)))
                exam.append(hold[tuple(r["child"])])
            stats[policy] = dict(rmse=float(np.sqrt(np.mean(mse))),mse=mse,
                exam=float(np.mean(exam)),paired=exam,components=np.mean(exam,axis=0).tolist(),
                elastic_switches=sum(r["bare_pick"]!=r["pick"] for r in rows))
        ref = stats["confirm"]
        for policy,v in stats.items():
            v["forecast_wtl"] = tally(np.subtract(ref["mse"],v["mse"]))
            v["exam_wtl"] = tally(np.subtract(ref["paired"],v["paired"]).mean(axis=1))
            v["changed"] = sum(a["pick"]!=b["pick"] for a,b in zip(policies["confirm"],policies[policy]))
        report[stage] = stats
    return report


if __name__=="__main__":
    verify = "--verify" in sys.argv
    for task in ("motion","memory"):
        if "--train" in sys.argv:
            train(task,verify)
        else:
            report = assess(task,verify)
            save("confirm-results-"+task,report,verify)
            for stage,stats in report.items():
                for policy,s in stats.items():
                    print(task,stage,policy,round(s["rmse"],4),round(s["exam"],4),
                          s["forecast_wtl"],s["exam_wtl"],s["changed"],s["elastic_switches"])
