"""Learn a recurrent choice between an informative pair and a private random action."""
import json
import sys
import numpy as np
from .questions import HERE, trial, plans, fresh, summarize
from .echo import measure


class Policy:
    def __init__(self, weights):
        self.w = np.asarray(weights).T
        self.memory = 0.
        self.used = []

    def __call__(self, t, belief, planned, random):
        low, high = np.minimum(*belief), np.maximum(*belief)
        a,b,c,d,e,f,g,h = self.w
        self.memory = np.clip(a+b*low+c*high+d*self.memory, 0, 1)
        explore = e+f*low+g*high+h*self.memory > 0
        self.used.append(explore)
        return np.where(explore, random, planned)


def fit(model, seed):
    rng = np.random.default_rng(seed+3000)
    mean = np.zeros(8)
    scale = np.full(8, 2.)
    gain = plans(model)
    history = []
    for _ in range(16):
        w = rng.normal(mean,scale,(24,8))
        data = fresh(int(rng.integers(10**9)),24)
        inputs = [np.concatenate([x]*24) for x in data]
        delay = np.tile(rng.permutation(np.repeat([-1,2,4],8)),24)
        policy = Policy(np.repeat(w,24,axis=0))
        calls, _, _ = trial(model,inputs,"keep","learned",gain,lag=delay,controller=policy)
        reward = np.isin(calls,[1,2]) - .025*np.array(policy.used).T
        fitness = reward.reshape(24,24,-1).mean((1,2))
        elite = w[np.argsort(fitness)[-6:]]
        mean = elite.mean(0)
        scale = np.maximum(.15, elite.std(0))
        history.append([float(fitness.mean()),float(fitness.max())])
    return dict(weights=mean.tolist(), history=history)


def check(model, weights, data):
    gain = plans(model)
    runs = {}
    replay = {}
    lag_results = {}
    change, side = data[-2:]
    idx = np.arange(len(side))[:,None], change[:,None]+np.arange(31,41)
    for mode in ("keep","switch","cut",0,1,2,4,6,8):
        lag = mode if isinstance(mode,int) else None
        name = "keep" if lag is not None else mode
        policy = Policy(weights)
        result = trial(model,data,name,"learned",gain,lag=lag,controller=policy)
        calls, a, _ = result
        yoked = trial(model,data,name,"yoked",replay=np.roll(a,1,axis=0),lag=lag)
        used = float(np.array(policy.used).T[idx].mean())
        if lag is None:
            runs[name], replay[name] = result,yoked
            if name == "keep":
                base = a
                steady = used
        else:
            lag_results[lag] = dict(random_fraction=used, live=measure(data,calls,a,base),
                                    replay=measure(data,yoked[0],yoked[1],base))
    return dict(steady=steady,live=summarize(data,runs),replay=summarize(data,replay),lags=lag_results)


if __name__ == "__main__":
    models = json.loads((HERE/"beliefs.json").read_text())
    if sys.argv[1] == "train":
        out = {k:fit(m,int(k)) for k,m in models.items()}
    else:
        policies = json.loads((HERE/"policy.json").read_text())
        data = fresh(20261219,512)
        out = {k:check(m,policies[k]["weights"],data) for k,m in models.items()}
    print(json.dumps(out,indent=2))
