"""Learn an investigation threshold, then cross the action tapes between conditions."""
import sys
import json
import numpy as np
from .questions import HERE, plans, trial, fresh
from .policy import Policy, check


def gate(level):
    # Same port as the recurrent learner, only the lower input remains.
    return [0,0,0,0,-level,1,0,0]


def fit(model, seed, sustained=False):
    data = fresh(seed+7100,384)
    lag = np.repeat([-1,2,4],[192,96,96])
    gain = plans(model)
    scores = []
    for i in range(21):
        control = Policy(gate(i/20))
        calls, _, _ = trial(model,data,"keep","learned",gain,lag=lag,controller=control)
        unique = np.isin(calls,[1,2])
        if sustained:
            groups = np.lib.stride_tricks.sliding_window_view(calls,10,axis=1)
            stable = unique[:,9:] & (groups == groups[:,:,0,None]).all(-1)
            score = stable.mean() - .025*np.mean(control.used)
        else:
            score = (unique-.025*np.array(control.used).T).mean()
        scores.append(float(score))
    return dict(level=int(np.argmax(scores))/20, fitness=scores)


def episode_data(seed=20261220):
    rng = np.random.default_rng(seed)
    actions, other, spare = rng.integers(4,size=(3,1024,160))
    start = np.tile(rng.integers(40,64,512),2)
    return actions[:,None],other,spare,start,rng.integers(2,size=1024)


def episode(model, weights, data):
    lag = np.repeat([2,-1],512)
    control = Policy(weights)
    live, a, _ = trial(model,data,"keep","learned",plans(model),lag=lag,controller=control,duration=48)
    swapped, _, _ = trial(model,data,"keep","yoked",replay=np.roll(a,512,axis=0),lag=lag,duration=48)
    start, side = data[-2:]
    use = np.array(control.used).T
    out = {}
    for key, offset in (("before",-10),("during",31),("after",79)):
        idx = np.arange(len(side))[:,None], start[:,None]+offset+np.arange(10)
        right = side[:,None]+1
        good = (live[idx]==right).all(axis=1)
        other = (swapped[idx]==right).all(axis=1)
        out[key] = {name:dict(random=float(use[idx][sl].mean()),
                              live=int(good[sl].sum()), replay=int(other[sl].sum()),
                              live_only=int((good & ~other)[sl].sum()),
                              replay_only=int((other & ~good)[sl].sum()))
                    for name, sl in (("echo",slice(512)),("sham",slice(512,None)))}
    def trace(i):
        sl = slice(start[i]-8,start[i]+90)
        return dict(trial=int(i),tick=int(start[i]),side="LR"[side[i]],
                    use="".join("! " [int(not v)] for v in use[i,sl]),
                    report="".join(".LR?"[v] for v in live[i,sl]),
                    replay="".join(".LR?"[v] for v in swapped[i,sl]))
    out["example"] = trace(0)
    return out


if __name__ == "__main__":
    models = json.loads((HERE/"beliefs.json").read_text())
    if sys.argv[1] == "train":
        out = {k:fit(m,int(k)) for k,m in models.items()}
    else:
        data = episode_data()
        controls = fresh(20261221,1024)
        recurrent = json.loads((HERE/"policy.json").read_text())
        gates = json.loads((HERE/"gates.json").read_text())
        out = {}
        for k,m in models.items():
            w = gate(gates[k]["level"])
            variants = dict(gate=w, recurrent=recurrent[k]["weights"], random=gate(0), planned=gate(1))
            out[k] = {name:episode(m,weights,data) for name,weights in variants.items()}
            out[k]["controls"] = check(m,w,controls)
    print(json.dumps(out,indent=2))
