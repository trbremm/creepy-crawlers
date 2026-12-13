"""Causal touch detection with gaps and clustered taps."""
import argparse
import json
from pathlib import Path
import numpy as np

FROZEN = json.loads((Path(__file__).parent/"results/pascal_touch.json").read_text())["arms"]["raw4"]["threshold"]
KINDS = ("steady","gaps","single","cluster")


def dataset(seed, strengths, starts):
    rng = np.random.default_rng(seed)
    records = []
    for i,a in enumerate(strengths):
        for j,t in enumerate(starts):
            noise = rng.normal(0,.02,128)
            amplitude = a*(-1)**(i+j)
            second = int(rng.integers(3,5))
            masks = [range(12), [k for k in range(12) if k not in (2,7)],
                     range(int(rng.integers(1,4))), [0,1,second,second+1]]
            for kind, mask in zip(KINDS,masks,strict=True):
                x = noise.copy()
                x[t+np.asarray(mask)] += amplitude
                records.append(dict(kind=kind,onset=t,amplitude=amplitude,signal=x.tolist()))
    return records


def evaluate(records,scores,threshold):
    active = scores > threshold
    alarms = np.where(active.any(axis=1),active.argmax(axis=1),128)
    correct = dict.fromkeys(KINDS,0)
    latencies = []
    for t,r in zip(alarms,records,strict=True):
        k = r["kind"]
        ok = 3 <= t-r["onset"] < 12 if k in KINDS[:2] else t==128
        if ok:
            correct[k]+=1
            if t<128:
                latencies.append(int(t-r["onset"]))
    return dict(correct=correct,alarms=alarms.tolist(),latencies=latencies,
                accuracy=sum(correct.values())/len(records),threshold=float(threshold))


def scores(records,width):
    x = np.abs([r["signal"] for r in records])
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(x,((0,0),(width-1,0))),width,axis=1)
    return np.sort(windows,axis=2)[:,:,-4]


def run():
    train = dataset(401,[.05,.07,.095,.18,.42],[6,35,70])
    fresh = dataset(402,[.045,.06,.08,.115,.24,.63],[10,22,46,64,91])
    result = dict(calibration=train,fresh=fresh,arms={})
    for width in (4,6):
        x,y = scores(train,width),scores(fresh,width)
        best = max(np.arange(20,101,2)/1000,key=lambda h:(evaluate(train,x,h)["accuracy"],h))
        for name,h in (("frozen",FROZEN),("fit",best)):
            test = evaluate(fresh,y,h)
            for r,t in zip(fresh,test["alarms"],strict=True):
                hits = [abs(a)>h for a in r["signal"]]
                assert t == next((i for i in range(128) if sum(hits[max(0,i-width+1):i+1])>=4),128)
            result["arms"][name+str(width)] = dict(calibration=evaluate(train,x,h),test=test)
            print(name,width,h,test["correct"],test["accuracy"],np.median(test["latencies"]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    result = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(result,f,allow_nan=False)
