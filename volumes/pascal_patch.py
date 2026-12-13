"""Sustained touch patch vs one live faulty sensor, with a matched dead lane."""
from .pascal_bank import propagate, shift, np, json, argparse
from .pascal_transfer import load

DELAY = 4
TICKS = 80


def make(seed, levels, starts):
    rng = np.random.default_rng(seed)
    inputs, cases = [], []
    for a in levels:
        for t in starts:
            noise = np.zeros((TICKS,17))
            noise[:,2:15] = rng.normal(0,.02,(TICKS,13))
            center = int(rng.integers(4,13))
            side = int(rng.choice((-1,1)))
            strength = float(rng.choice((-a,a)))
            for missing in (False,True):
                for patch in (False,True):
                    x = noise.copy()
                    if patch:
                        x[t:t+12,center-2:center+3] += strength*np.array([.7,.9,1,.9,.7])
                    else:
                        x[t:t+12,center+side] += strength
                    if missing:
                        x[:,center] = 0.
                    inputs.append(x)
                    cases.append(dict(amplitude=strength,start=t,missing=missing,patch=patch,
                                      center=center,side=side))
    return np.stack(inputs,axis=1), cases


def smooth(x, weights):
    h = len(weights)//2
    pad = np.pad(x,((0,0),(0,0),(h,h)))
    return sum(w*pad[:,:,i:i+x.shape[-1]] for i,w in enumerate(weights))/sum(weights)


def streams(x):
    direct = np.pad(x,((DELAY,0),(0,0),(0,0)))[:TICKS]
    yield "raw",direct
    yield "box3",smooth(direct,[1]*3)
    yield "box5",smooth(direct,[1]*5)
    z = direct
    for step in (1,-1,1,-1):
        z = (z+shift(z,step))/2
    if not np.allclose(z,smooth(direct,[1,4,6,4,1]),atol=1e-12,rtol=0):
        raise ValueError("Linear Pascal differs from direct convolution")
    yield "binomial",z


def score(values):
    x = np.abs(values)
    minimum = np.minimum.reduce([np.pad(x,((i,0),(0,0),(0,0)))[:TICKS] for i in range(4)])
    return minimum.max(axis=2)


def assess(series, labels, h):
    active = series>h
    alarm = np.where(active.any(axis=0),active.argmax(axis=0),TICKS)
    hits, false = 0, 0
    for t,case in zip(alarm,labels,strict=True):
        if case["patch"]:
            hits += int(3 <= t-case["start"]-DELAY < 12)
        else:
            false += int(t<TICKS)
    return dict(hits=hits,false=false,correct=hits+len(labels)//2-false,alarms=alarm.tolist())


def run():
    train,meta = make(501,[.085,.13,.2,.31,.46,.65],[4,13,25,44])
    fresh,test = make(502,[.075,.105,.16,.23,.285,.39,.51,.72],[6,10,21,31,38,52])
    # Exclude dead-lane calibration streams altogether.
    samples = [i for i,c in enumerate(meta) if not c["missing"]]
    cal = [meta[i] for i in samples]
    inputs = np.concatenate([train[:,samples],fresh],axis=1)
    changed = fresh[:,:4].copy()
    changed[30:, :, 8] += .7
    x = np.concatenate([inputs, changed],axis=1)
    results = dict(calibration=cal, fresh=test, arms={}, checkpoints={})

    def evaluate(name,y):
        n = len(cal)
        if not np.allclose(y[:34,-4:],y[:34,n:n+4],rtol=0,atol=1e-10):
            raise ValueError("Future leakage")
        thresholds = np.unique(y[:,:n])
        h = max(thresholds,key=lambda a:(assess(y[:,:n],cal,a)["correct"],a))
        arm = dict(threshold=float(h),calibration=assess(y[:,:n],cal,h),scores=y[:,:-4].tolist())
        for condition in (False,True):
            ix = [i for i,c in enumerate(test) if c["missing"] == condition]
            arm["dead" if condition else "intact"] = assess(y[:,[n+i for i in ix]],[test[i] for i in ix],h)
        results["arms"][name] = arm
        print(name,round(h,6),*(tuple(arm[c][k] for k in ("hits","false","correct"))
                              for c in ("calibration","intact","dead")),flush=True)

    for name,values in streams(x):
        evaluate(name,score(values))
    for seed,relay in load().items():
        results["checkpoints"][seed] = dict(identity=relay.identity,checks=relay.checks)
        batches = []
        for i in range(0,x.shape[1],16):
            out,_ = propagate(relay,x[:,i:i+16],[1.]*4,quiet_depth=0)
            pascal,bank = out[:,0],out[:,1]
            post = smooth(bank,[1,4,6,4,1])
            batches.append(np.stack([score(a) for a in (pascal,bank,post)]))
        for name,y in zip(("pascal","straight","post"),np.concatenate(batches,axis=2),strict=True):
            evaluate(f"s{seed}_{name}",y)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as file:
            json.dump(data,file,allow_nan=False)
