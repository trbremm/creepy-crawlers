"""Examiner-only causal linear reader. No connection to the animal's motor ports."""
import argparse
import json
import subprocess
from pathlib import Path
import numpy as np
from .fusion_memory import ROOT, fusion_memory


def clips(mesh, state=None):
    js = "pandora/fusion_stream.mjs"
    return json.loads(subprocess.check_output(
        ["node", "--permission", "--allow-fs-read="+js,
         "--allow-fs-read=volumes/voice.mjs", js], cwd=ROOT, timeout=180,
        input=json.dumps(dict(mesh=mesh, state=state)).encode()))


def delays(x, depth):
    # One shared bank of causal contacts applied independently to every point.
    padded = np.pad(x, ((0,0),(depth-1,0),(0,0)))
    return np.lib.stride_tricks.sliding_window_view(padded, depth, axis=1)


def frames(rows):
    return np.asarray([r["frames"] for r in rows])


def fit(train, depth):
    x = delays(frames(train),depth).reshape(-1,depth)
    y = np.zeros_like(frames(train))
    for i,r in enumerate(train):
        y[i,58,r["a"]] = 1
    return np.linalg.solve(x.T@x + np.eye(depth)*1e-10, x.T@y.ravel())


def grade(rows, weights, threshold):
    # The examiner knows the arrival targets. The filter receives no onsets.
    x = frames(rows)
    score = delays(x,len(weights)) @ weights
    target = np.zeros_like(x, dtype=bool)
    for i,r in enumerate(rows):
        target[i,58,r["a"]] = True
        target[i,58+r["gap"],r["d"]] = True
    out={}
    for gap in (0,1,6,12,24):
        subset=[r["gap"]==gap for r in rows]
        wanted=target[subset]
        z=score[subset]
        emit=z>.5
        # A separate diagnostic waits one tick for a local peak. It cannot
        # emit two adjacent peaks on the same receptor.
        padded=np.pad(z,((0,0),(1,1),(0,0)))
        peaks=(z>threshold)&(z>padded[:,:-2])&(z>=padded[:,2:])
        ranks=[]
        for r in z:
            if gap:
                ranks.append([int(r[58].argmax()),int(r[58+gap].argmax())])
            else:
                ranks.append(sorted(np.argsort(r[58])[-2:].tolist()))
        correct=sum(pair==[r["a"],r["d"]] for pair,r in zip(ranks,[r for r in rows if r["gap"]==gap]))
        out[gap]=dict(count=len(z),atKnownTimes=correct,exact=int(np.all(emit==wanted,axis=(1,2)).sum()),
                      extras=int((emit&~wanted).sum()),missed=int((wanted&~emit).sum()),
                      threshold=float(threshold),peakExact=int(np.all(peaks==wanted,axis=(1,2)).sum()),
                      peakExtras=int((peaks&~wanted).sum()),peakMissed=int((wanted&~peaks).sum()))
    return out


def study(checkpoints):
    mesh=fusion_memory.grow(fusion_memory.write())["stages"][-1]
    train=clips(mesh)
    filters={depth:fit(train,depth) for depth in (1,4,8,16)}
    thresholds={d:float(np.mean(np.diag((delays(frames(train),d)@w)[:,58,:]))*.5)
                for d,w in filters.items()}
    results={}
    for seed in (101,103,107):
        state=json.loads((checkpoints/f"seed{seed}.json").read_bytes())
        rows=clips(mesh,state)
        results[seed]={d:grade(rows,w,thresholds[d]) for d,w in filters.items()}
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("checkpoints",type=Path)
    parser.add_argument("dest",type=Path)
    args=parser.parse_args()
    results=study(args.checkpoints)
    with args.dest.open("x", encoding="utf8") as f:
        json.dump(results,f,indent=2)
        f.write("\n")
    for depth,rows in results[101].items():
        print(depth,[(k,r["atKnownTimes"],r["exact"],r["peakExact"]) for k,r in rows.items()])
