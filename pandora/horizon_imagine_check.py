"""Audit forecasts, measured choices and out-of-world consequences separately."""
import sys
import numpy as np
from .horizon_branch import uniform,tally
from .horizon_imagine import TASKS
from .horizon_transfer import OUT, read, save


def interaction(x):
    return x[...,1,:]-x[...,0,:]


def audit(task):
    plans = read(OUT/("imagine-plan-"+task+".json"))
    table = np.array(read(OUT/("imagine-scores-"+task+".json")))
    assert len(plans)==12 and len(table)==24
    names = plans[0]["options"][0]["actions"]
    losses = {name:[] for name in list(names)+["uniform","parent","first_five","oracle"]}
    examples,actual,predicted,valid = [],[],{},[]
    for n,p in enumerate(plans):
        d,e = table[n],table[n+12]
        def rank(cell):
            return d[cell].mean(),cell
        prefix = []
        for i,j,seen in p["prefix"]:
            np.testing.assert_array_equal(seen,d[i,j])
            prefix.append((i,j))
        assert len(set(prefix))==5 and prefix[0]==(0,0)
        i = p["material"]
        assert min(prefix[:4],key=rank)==(i,0)
        ordered = sorted(np.ndindex(d.shape[:2]),key=rank)
        weights = uniform(ordered)
        losses["uniform"].append(np.average([e[c] for c in weights],weights=list(weights.values()),axis=0))
        losses["parent"].append(e[0,0])
        losses["first_five"].append(e[min(prefix,key=rank)])
        valid.append(i!=0)
        outcomes = {name:[] for name in list(names)+["oracle"]}
        for opt in p["options"]:
            j = opt["edit"]
            pair = [(i,j),(0,j)]
            assert not set(pair).intersection(prefix)
            measured = d[[i,0],j]
            actual.append(measured)
            for name,guess in opt["predictions"].items():
                predicted.setdefault(name,[]).append(guess)
                assert opt["actions"][name]==int(np.mean(guess[1])<np.mean(guess[0])-1e-12)
            choices = [min(prefix+[c],key=rank) for c in pair]
            for name,side in opt["actions"].items():
                outcomes[name].append(e[choices[side]])
            outcomes["oracle"].append(e[choices[int(measured[1].mean()<measured[0].mean())]])
            examples.append(dict(world=n,edit=j,material=i,actual=measured.tolist(),
                                 chosen=[list(c) for c in choices],exam=[e[c].tolist() for c in choices]))
        for name,values in outcomes.items():
            losses[name].append(np.mean(values,axis=0))
    def reshape(x):
        return np.array(x).reshape(12,-1,2,2)
    truth = reshape(actual)
    forecast = {}
    for name,p in predicted.items():
        guess = reshape(p)
        diff = interaction(guess)-interaction(truth)
        mse = np.mean(diff**2,axis=(1,2))
        def direction(v):
            x = interaction(v).mean(axis=-1)
            return np.where(abs(x)<1e-12,0,np.sign(x))
        comparisons = (direction(guess)*direction(truth))[valid]
        actions = direction(guess)<0
        benefit = interaction(truth).mean(axis=-1)
        regret = np.where(actions,benefit,0)-np.minimum(0,benefit)
        forecast[name] = dict(interaction=float(np.sqrt(mse[valid].mean())),
                              rmse_by_world=np.sqrt(mse).tolist(),
                              components=np.sqrt(np.mean((guess[valid]-truth[valid])**2,axis=(0,1,2))).tolist(),
                              direction=tally(-comparisons),founder=int(actions.sum()),
                              regret=float(regret[valid].mean()))
    for v in forecast.values():
        v["imagine_wtl"] = tally((np.array(forecast["imagine"]["rmse_by_world"])-
                                  np.array(v["rmse_by_world"]))[valid])
    scores = {}
    for name,rows in losses.items():
        delta = (np.array(losses["imagine"])-rows).mean(axis=1)
        scores[name] = dict(mean=float(np.mean(rows)),components=np.mean(rows,axis=0).tolist(),
                            worlds=np.array(rows).tolist(),imagine_wtl=tally(delta))
    return dict(valid=valid,forecast=forecast,scores=scores,examples=examples)


if __name__=="__main__":
    results = {task:audit(task) for task in TASKS}
    save("imagine-results",results,"--verify" in sys.argv)
    for task,r in results.items():
        print(task,sum(r["valid"]))
        for k,f in r["forecast"].items():
            print(k,round(f["interaction"],3),f["direction"],f["imagine_wtl"],round(f["regret"],3))
        for k,s in r["scores"].items():
            print(k,round(s["mean"],3),s["imagine_wtl"])
