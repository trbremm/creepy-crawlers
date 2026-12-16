"""Sleep chooses a single channel, or keeps the pooled answer, per visited address."""
import json
import sys
import numpy as np
from volumes.sleep_split import ChannelContest
from .sleep_split import fork, later, recipe, sleep_split, disconnect, save, ROOT
from .split_held import HELD
from .reinforcers import TOUCH

ARMS = ("pool","early","selected","shuffle","exchange","direct","cue_swap")


def fit(board,seed,swap):
    r,y,x = fork(board,seed,swap)
    law = board["quiet"]["competition"]
    models = {}
    for arm in ("selected","early","shuffle"):
        m = ChannelContest(r,law,arm)
        m.sleep(y,x,np.random.default_rng(1168) if arm=="shuffle" else None)
        models[arm] = m
    return models,y,x


def examine(board,seed,swap):
    models,train,ctx = fit(board,seed,swap)
    m = models["selected"]
    axis = m.reader.axis
    test,x = later(seed,swap)
    a = test[:,:5]
    forecasts = {k:v.predict(a,x)[0] for k,v in models.items()}
    for k in ("pool","exchange"):
        forecasts[k] = m.predict(a,x,k)[0]
    # External diagnostic bound. Direct grouping by the supplied late
    # pressure pattern. Withhold the outcome, use only sleeping examples.
    forecasts["direct"] = forecasts["pool"].copy()
    alternate = x.copy()
    for i,address in enumerate(a):
        mask = (train[:,:5]==address).all(axis=1)
        same = mask & (ctx[:,19:]==x[i,19:]).all(axis=1)
        if same.any():
            forecasts["direct"][i] = train[same,5:].mean(axis=0) @ axis.T
        other = mask & ~(ctx[:,19:]==x[i,19:]).all(axis=1)
        if other.any():
            alternate[i,19:] = ctx[other,19:][0]
    forecasts["cue_swap"] = m.predict(a,alternate)[0]
    truth = test[:,5:] @ axis.T
    errors = {k:np.square(v-truth).mean(axis=1) for k,v in forecasts.items()}
    details = []
    for address,j in m.winners.items():
        subset = (a==address).all(axis=1)
        trained = (train[:,:5]==address).all(axis=1)
        main = m.maps[address]
        # Only evaluation sees the simulator's booth and role.
        booth = TOUCH.index(address[:2])
        half = int(np.sign(address[2])!=(-1 if seed%2 else 1))
        role = "steady" if booth==2 else "useful" if booth==((seed+half+swap)%2) else "sham"
        details.append(dict(address=list(address),winner=j,role=role,
            sites=int(main["active"].sum()),train=int(trained.sum()),test=int(subset.sum()),
            shuffle=models["shuffle"].winners[address],early=models["early"].winners[address],
            sse={k:float(v[subset].sum()) for k,v in errors.items()}))
    return dict(seed=seed,swap=swap,details=details,visits=len(test),
        error={k:v.tolist() for k,v in errors.items()},
        winners=[m.winners.get(tuple(z),-1) for z in a])


def summary(rows):
    for k in ARMS:
        print(k,np.mean([r["error"][k] for r in rows]),
              sum(sum(r["error"][k])<sum(r["error"]["pool"]) for r in rows))
    for role in ("useful","sham","steady"):
        for motor in (0,1):
            rr = [d for r in rows for d in r["details"] if d["role"]==role and d["address"][4]==motor]
            print(role,motor,len(rr),"early,pressure,none",
                  sum(0<=d["winner"]<19 for d in rr),sum(d["winner"]>=19 for d in rr),
                  sum(d["winner"]<0 for d in rr),sum(d["test"] for d in rr))
    for r in rows:
        print(r["seed"],r["swap"],*[round(np.mean(r["error"][k]),6) for k in ARMS])


if __name__=="__main__":
    disconnect()
    card = sleep_split.contest(recipe())
    board = sleep_split.develop(card)
    report = dict(genome=card,rows=[examine(board,s,w) for s,_ in HELD for w in (0,1)])
    summary(report["rows"])
    file = ROOT/"contest.json"
    if "--check" in sys.argv:
        assert json.loads(file.read_bytes())==report
    else:
        save(file,report)
