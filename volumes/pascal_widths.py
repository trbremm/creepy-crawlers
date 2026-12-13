"""Frozen transfer across patch widths, dead lanes and clustered taps."""
from .pascal_bank import Relay, ROOT, np, json, argparse, propagate
from .pascal_patch import streams, smooth, score, assess, make, TICKS, DELAY

KINDS = ("patch","single","total","cluster")
DROPS = ("intact","center","edge")


def dataset(seed=601, levels=(.065,.09,.145,.255,.42,.6), starts=(7,17,26,41,54)):
    rng = np.random.default_rng(seed)
    trials, signals = [], []
    for a in levels:
        for start in starts:
            noise = np.zeros((TICKS,17))
            noise[:,2:15] = rng.normal(0,.02,(TICKS,13))
            center = int(rng.integers(5,12))
            side = int(rng.choice([-1,1]))
            strength = float(rng.choice([-a,a]))
            gap = int(rng.integers(1,3))
            for width in (3,5,7):
                radius = width//2
                profile = np.zeros(17)
                profile[center-radius:center+radius+1] = strength*np.interp(
                    np.linspace(-1,1,width),[-1,-.5,0,.5,1],[.7,.9,1,.9,.7])
                for drop,dead in zip(DROPS,(None,center,center+side*radius)):
                    target = profile.copy()
                    if dead is not None:
                        target[dead] = 0.
                    for kind in KINDS:
                        x = noise.copy()
                        if kind=="patch":
                            x[start:start+12] += target
                        elif kind=="cluster":
                            x[start+np.array([0,1,2+gap,3+gap])] += target
                        else:
                            x[start:start+12,center-side] += strength if kind=="single" else target.sum()
                        if dead is not None:
                            x[:,dead] = 0.
                        trials.append(dict(kind=kind,drop=drop,width=width,start=start,
                                           strength=strength,center=center,side=side,gap=gap))
                        signals.append(x)
    return np.stack(signals,axis=1),trials


def support(raw, number):
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(abs(raw),((0,0),(0,0),(2,2))),5,axis=2)
    return np.sort(windows,axis=-1)[:,:,:,-number]


def thresholds():
    prior = json.loads((ROOT/"results/pascal_patch.json").read_text())
    limits = {name:r["threshold"] for name,r in prior["arms"].items()
              if not name.startswith(("s1","s2"))}
    x,records = make(501,[.085,.13,.2,.31,.46,.65],[4,13,25,44])
    ix = [i for i,r in enumerate(records) if not r["missing"]]
    train = [records[i] for i in ix]
    assert prior["calibration"]==train
    raw = next(streams(x[:,ix]))[1]
    for n in (2,3):
        y = score(support(raw,n))
        limits[f"active{n}"] = float(max(np.unique(y),key=lambda h:(assess(y,train,h)["correct"],h)))
    return limits


def summary(cases, alarms):
    rows = {}
    for i,c in enumerate(cases):
        key = f"{c['width']}_{c['drop']}"
        r = rows.setdefault(key,dict.fromkeys(KINDS,0))
        if c["kind"]=="patch":
            r["patch"] += int(3 <= alarms[i]-c["start"]-DELAY < 12)
        else:
            r[c["kind"]] += int(alarms[i]<TICKS)
    return rows


def run():
    limits = thresholds()
    signals,cases = dataset()
    changed = signals[:,:4].copy()
    changed[33:,:,8] += .6
    signals = np.concatenate([signals,changed],axis=1)
    relay = Relay(json.loads((ROOT/"boards/relay.weights.json").read_text()))
    result = dict(cases=cases,identity=relay.identity,arms={})

    def evaluate(name,y):
        if not np.allclose(y[:33+DELAY,:4],y[:33+DELAY,-4:],atol=1e-10,rtol=0):
            raise ValueError("Future leakage")
        y = y[:,:-4]
        active = y>limits[name]
        alarms = np.where(active.any(axis=0),active.argmax(axis=0),TICKS).tolist()
        rows = summary(cases,alarms)
        total = [sum(r[k] for r in rows.values()) for k in KINDS]
        balanced = (total[0]/270+1-sum(total[1:])/810)/2
        print(name,limits[name],total,balanced,flush=True)
        result["arms"][name] = dict(threshold=limits[name],rows=rows,alarms=alarms,
                                     balanced=balanced,scores=y.tolist())

    for name,values in streams(signals):
        evaluate(name,score(values))
        if name=="raw":
            for n in (2,3):
                evaluate(f"active{n}",score(support(values,n)))
    batches = []
    for i in range(0,signals.shape[1],16):
        out,_ = propagate(relay,signals[:,i:i+16],[1.]*4,quiet_depth=0)
        pascal,bank = out[:,0],out[:,1]
        post = smooth(bank,[1,4,6,4,1])
        batches.append(np.stack([score(a) for a in (pascal,bank,post)]))
    for name,y in zip(("pascal","straight","post"),np.concatenate(batches,axis=2),strict=True):
        evaluate(f"s3_{name}",y)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    result = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as file:
            json.dump(result,file,allow_nan=False)
