"""Audit only after the learner's entire trajectory is sealed."""
import sys
import numpy as np
from .horizon_transfer import OUT, read, save
from .horizon_branch import uniform,tally


def audit(task):
    rows = read(OUT/("surprise-stream-"+task+".json"))["rows"]
    grid = np.array(read(OUT/("surprise-scores-"+task+".json")))
    assert len(rows)==len(grid)==24 and np.isfinite(grid).all()
    models = list(rows[-1]["predictions"])
    policies = list(rows[-1]["picks"])+["first_five","parent","uniform_menu","uniform_grid"]
    errors = {k:[] for k in models}
    chosen = {k:[] for k in models}
    exams = {k:[] for k in policies}
    log = []
    visited = set()
    for t,r in enumerate(rows):
        idx = r["picks"]["live"]
        i = r["material"]
        j,s = r["options"][idx]
        assert r["seen"][-1][:2]==[(i,0)[s],j]
        if t<12:
            visited.add((i,j,s))
            continue
        n = t-12
        world,exam = grid[n],grid[n+12]
        prefix = [(a,b) for a,b,v in r["seen"][:5]]
        assert len(set(prefix))==5 and prefix[0]==(0,0)
        def rank(cell):
            return world[cell].mean(),cell
        assert min(prefix[:4],key=rank)==(i,0)
        for a,b,v in r["seen"]:
            np.testing.assert_array_equal(world[a,b],v)
        options = [((i,0)[face],edit) for edit,face in r["options"]]
        assert not set(prefix).intersection(options) and len(set(options))==len(options)
        truth = np.array([world[c] for c in options])
        for name in models:
            pred = np.array(r["predictions"][name])
            assert int(pred.mean(axis=1).argmin())==r["picks"][name]
            err = (pred-truth)**2
            errors[name].append(float(err.mean()))
            chosen[name].append(float(err[idx].mean()))
        children = [min(prefix+[c],key=rank) for c in options]
        for name,pick in r["picks"].items():
            exams[name].append(exam[children[pick]])
        exams["first_five"].append(exam[min(prefix,key=rank)])
        exams["parent"].append(exam[0,0])
        exams["uniform_menu"].append(np.mean([exam[c] for c in children],axis=0))
        weights = uniform(sorted(np.ndindex(world.shape[:2]),key=rank))
        exams["uniform_grid"].append(np.average([exam[c] for c in weights],weights=list(weights.values()),axis=0))
        log.append(dict(repeated=(i,j,s) in visited,options=[list(c) for c in options],
                        children=[list(c) for c in children],truth=truth.tolist()))
        visited.add((i,j,s))

    def forecasts(data):
        return {name:dict(rmse=float(np.sqrt(np.mean(v))),per_world=np.sqrt(v).tolist(),
                          live_wtl=tally(np.subtract(data["live"],v))) for name,v in data.items()}

    def performance(name,values):
        delta = np.subtract(exams["live"],values).mean(axis=1)
        return dict(mean=float(np.mean(values)),components=np.mean(values,axis=0).tolist(),
                    worlds=np.array(values).tolist(),live_wtl=tally(delta),
                    changed=sum(r["picks"]["live"]!=r["picks"][name] for r in rows[12:])
                            if name in rows[-1]["picks"] else None)

    before = np.array([r["surprise"] for r in rows])
    after = np.array([np.subtract(r["seen"][-1][2],r["after"]) for r in rows])
    return dict(menu=forecasts(errors),selected=forecasts(chosen),
                exam={name:performance(name,v) for name,v in exams.items()},
                immediate=np.sqrt(np.mean(np.square([before,after]),axis=(1,2))).tolist(),
                leak=max(r["leak"] for r in rows),log=log)


if __name__=="__main__":
    result = {k:audit(k) for k in ("motion","memory")}
    save("surprise-results",result,"--verify" in sys.argv)
    for task,r in result.items():
        print(task,r["immediate"],r["leak"],sum(v["repeated"] for v in r["log"]))
        for key in ("menu","selected","exam"):
            for name,v in r[key].items():
                print(key,name,round(v.get("mean",v.get("rmse")),5),v["live_wtl"],v.get("changed",""))
