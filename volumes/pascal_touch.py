"""Causal isolated discrimination with matched brief and sustained contacts."""
from .pascal_bank import propagate, np, json, argparse
from .pascal_transfer import load
from .pascal_two import read

TICKS = 128
LAG = 20


def cases(seed, strengths, starts):
    rng = np.random.default_rng(seed)
    trials, inputs = [], []
    for i, a in enumerate(strengths):
        for j, onset in enumerate(starts):
            noise = rng.normal(0,.02,TICKS)
            amplitude = a*(-1)**(i+j)
            for duration in (int(rng.integers(1,4)),int(rng.integers(10,15))):
                signal = noise.copy()
                signal[onset:onset+duration] += amplitude
                trials.append(dict(onset=onset, amplitude=amplitude, duration=duration))
                inputs.append(signal)
    return trials, np.array(inputs).T


def relay_scores(relay, inputs):
    schedule = read("shared")["none"]["multipliers"]
    scores = []
    for i in range(0,inputs.shape[1],8):
        x = inputs[:,i:i+8]
        lanes = np.zeros((TICKS,x.shape[1],21))
        lanes[:,:,10] = x
        out,_ = propagate(relay,lanes,schedule)
        scores.append(np.abs(out).sum(axis=-1))
    return np.concatenate(scores,axis=2).swapaxes(0,1)


def first(scores, threshold):
    active = scores > threshold
    return np.where(active.any(axis=0),active.argmax(axis=0),TICKS)


def assess(scores, threshold, trials):
    alarms = first(scores,threshold)
    correct, latencies = [], []
    for t,trial in zip(alarms,trials,strict=True):
        onset,duration = trial["onset"],trial["duration"]
        if duration<4:
            correct.append(bool(t==TICKS))
        else:
            ok = onset+LAG+3 <= t < onset+LAG+duration
            correct.append(bool(ok))
            if ok:
                latencies.append(int(t-onset))
    return dict(accuracy=sum(correct)/len(correct), brief=sum(correct[::2]),
                sustained=sum(correct[1::2]), latencies=latencies, alarms=alarms.tolist())


def observe(x, window):
    if window == 1:
        return x
    return np.minimum.reduce([np.pad(x,((n,0),(0,0)))[:TICKS] for n in range(window)])


def run():
    train,x = cases(301,[.10,.20,.40,.80],[4,18,32])
    test,y = cases(302,[.075,.135,.27,.54,.72,.95],[9,24,45,61])
    cutoff = 50
    changed = y[:,:2].copy()
    changed[cutoff:] += .75
    inputs = np.concatenate([x,y,changed],axis=1)
    data = dict(calibration=train, test=test, inputs=inputs[:,:-2].tolist(), arms={}, identities={})

    def evaluate(name,series):
        for w in (1,4):
            scores = observe(series,w)
            if not np.allclose(scores[:cutoff+LAG,-2:],scores[:cutoff+LAG,len(train):len(train)+2],
                               atol=1e-10,rtol=0):
                raise ValueError("Future changed the past")
            calibration = scores[:,:len(train)]
            fresh = scores[:,len(train):-2]
            # Choose the largest calibration threshold among ties.
            options = np.unique(calibration)
            threshold = max(options, key=lambda h: (assess(calibration,h,train)["accuracy"],h))
            result = dict(threshold=float(threshold), calibration=assess(calibration,threshold,train),
                          test=assess(fresh,threshold,test), scores=scores[:,:-2].tolist())
            data["arms"][name+str(w)] = result
            r = result["test"]
            print(name,w,threshold,result["calibration"]["accuracy"],r["brief"],r["sustained"],
                  np.median(r["latencies"]) if r["latencies"] else None,flush=True)

    evaluate("raw",np.pad(abs(inputs),((LAG,0),(0,0)))[:TICKS])
    for seed,relay in load().items():
        data["identities"][seed] = dict(identity=relay.identity,checks=relay.checks)
        pascal,bank = relay_scores(relay,inputs)
        evaluate(f"s{seed}_pascal",pascal)
        evaluate(f"s{seed}_bank",bank)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    result = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(result,f,allow_nan=False)
