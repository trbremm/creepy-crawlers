"""Independent assessment of internal rollouts against the rolling twin."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import gzip
import json
import subprocess
import numpy as np
from mendel import imagination
from .extrapolator import ROOT, SEEDS, TICKS, rms, save

PARENT=ROOT/"frankenbolt-extrapolator"
GOAL="Do that"


def metrics(probes,hold):
    plans=[p for r in probes for p in r["plans"] if p["hold"]==hold]
    def collect(group,key):
        return np.array([[s[key] for s in p[group]] for p in plans])
    truth=collect("actual","acceleration")
    pred=collect("path","forecast")
    stale=np.array([p["stale"] for p in plans])
    hits=collect("actual","hits")
    actions=collect("path","action")
    if not np.isfinite(pred).all() or pred.shape!=(len(probes)*3,25,2):
        raise ValueError("Invalid internal trace")
    stats={}
    for n in (1,2,5,10,25):
        t=n-1
        change=.02*(truth[:,:n]-pred[:,:n]).sum(1)
        stats[n*20]=dict(recursive=rms(truth[:,t]-pred[:,t]),zero=rms(truth[:,t]),
                         repeat=rms(truth[:,t]-pred[:,0]),stale=rms(truth[:,t]-stale[:,t]),
                         delta_v_error_mm_s=1000*rms(change),wall=int((hits[:,t]>0).sum()))
    return dict(count=len(plans),errors=stats,peak_request=float(np.linalg.norm(actions,axis=2).max()))


def trial(p,board,seed,verify):
    files=["pandora/imagination.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    args=dict(board=board,seed=seed,ticks=TICKS)
    data=json.loads(subprocess.run(cmd,cwd=ROOT,text=True,input=json.dumps(args),
                    stdout=subprocess.PIPE,check=True).stdout)
    if data["attempts"] or len(data["probes"])!=20:
        raise ValueError("Isolation or length")
    with gzip.open(PARENT/f"{seed}-live.json.gz","rt") as f:
        parent=json.load(f)["rows"]
    for row,old in zip(data["lives"],parent,strict=True):
        if row!={k:old[k] for k in row}:
            raise ValueError(f"Imagination affected live trace at {row['t']}")
    path=p/f"{seed}.json.gz"
    if verify:
        with gzip.open(path,"rt") as f:
            if json.load(f)!=data:
                raise ValueError("Changed trace")
    else:
        with gzip.open(path,"xt") as f:
            json.dump(data,f,allow_nan=False)
    print("Matched all live frames",seed,flush=True)
    return data["probes"]


def run(p,board,verify=False):
    with ThreadPoolExecutor(3) as pool:
        groups=list(pool.map(lambda s:trial(p,board,s,verify),SEEDS))
    report={k:{mode:metrics(probes,mode=="held") for mode in ("free","held")}
            for k,probes in zip([*map(str,SEEDS),"pooled"],groups+[sum(groups,[])])}
    if verify:
        if json.loads((p/"results.json").read_bytes())!=json.loads(json.dumps(report)):
            raise ValueError("Changed scores")
    else:
        save(p/"results.json",report)
    return dict(verified=verify,live_frames=TICKS*len(SEEDS),scores=report["pooled"])


def grow(request,folder):
    if request!=GOAL:
        raise ValueError("Different experiment")
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",dict(operation="pandora/imagination.py",request=request,
                               context="Feed imagined sensations back into the extrapolator itself",
                               seeds=SEEDS,ticks=TICKS))
    card=imagination.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=imagination.grow(card)
    save(p/"genome.json",card)
    save(p/"board.json",board)
    return run(p,board)


def verify(folder):
    p=Path(folder)
    card=json.loads((p/"genome.json").read_bytes())
    board=imagination.grow(card)
    if (board!=json.loads((p/"board.json").read_bytes()) or
            card["parent"]!=json.loads((PARENT/"genome.json").read_bytes()) or
            json.loads((p/"request.json").read_bytes())["request"]!=GOAL):
        raise ValueError("Changed experiment")
    return run(p,board,True)
