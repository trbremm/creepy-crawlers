"""Run a forecast loop with the physical, hive and network paths absent."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import subprocess
import numpy as np
from mendel import extrapolator
from .octet_roll import SOURCE, ROOT, save, digest
from .lobes import SEEDS,TICKS

GOAL="We need to design a brain that will route the senses and actions through an extrapolator volume and feed it back to the stem. (imagination, prediction)"


def rms(a):
    return float(np.sqrt(np.mean(np.sum(a*a,axis=-1))))


def measure(data):
    rows=data["rows"]
    branches=data["branches"]
    def col(k):
        return np.array([r[k] for r in rows[500:]])
    actual=col("next")
    imagined=np.array([r["imagined"] for r in branches])
    truth=np.array([r["actual"] for r in branches])
    if not np.isfinite(imagined).all() or not np.isfinite(actual).all():
        raise ValueError("Nonfinite prediction")
    for b in branches:
        np.testing.assert_array_equal(b["imagined"][0],rows[b["t"]]["forecast"])
    pos=np.array([[.15,.09]]+[r["position"] for r in rows])
    return dict(next_error=rms(actual-col("forecast")),persistence=rms(actual-col("acceleration")),
                zero=rms(actual),no_motor=rms(actual-col("blind")),
                alternate_error=rms(truth[:,1:]-imagined[:,1:]),
                same_prediction=rms(truth[:,1:]-imagined[:,0:1]),
                reversed_labels=rms(truth-imagined[:,::-1]),all_branches=rms(truth-imagined),
                path_mm=float(1000*np.linalg.norm(np.diff(pos,axis=0),axis=1).sum()))


def trial(p,board,seed,cut,verify):
    files=["pandora/extrapolator.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    args=dict(board=board,seed=seed,cut=cut,ticks=TICKS)
    data=json.loads(subprocess.run(cmd,cwd=ROOT,text=True,input=json.dumps(args),
                    stdout=subprocess.PIPE,check=True).stdout)
    if data["attempts"] or len(data["rows"])!=TICKS:
        raise ValueError("Isolation or length")
    key=f"{seed}-"+("cut" if cut else "live")
    path=p/(key+".json.gz")
    if verify:
        with gzip.open(path,"rt") as f:
            archived=json.load(f)
            if archived!=data:
                raise ValueError(key)
        args["resume"]=dict(checkpoint=archived["checkpoint"],rows=archived["rows"][TICKS//2:])
        receipt=json.loads(subprocess.run(cmd,cwd=ROOT,text=True,input=json.dumps(args),
                            stdout=subprocess.PIPE,check=True).stdout)
        if receipt!=dict(attempts=0,continued=TICKS//2):
            raise ValueError("Incomplete checkpoint continuation")
    else:
        with gzip.open(path,"xt") as f:
            json.dump(data,f,allow_nan=False)
    stats=measure(data)
    print(key,stats,flush=True)
    return key,stats,np.array([r["request"] for r in data["rows"]])


def run(p,board,verify=False):
    with ThreadPoolExecutor(3) as pool:
        cases=[(s,cut) for s in SEEDS for cut in (False,True)]
        results=list(pool.map(lambda c:trial(p,board,*c,verify),cases))
    stats={key:r for key,r,_ in results}
    for (name,row,a),(_,_,b) in zip(results[::2],results[1::2]):
        d=np.linalg.norm(a-b,axis=1)
        if d[0] or not np.any(d>1e-10):
            raise ValueError("No delayed feedback effect")
        row["first_change_tick"]=int(np.flatnonzero(d>1e-10)[0])+1
    if verify:
        if stats!=json.loads((p/"results.json").read_bytes()):
            raise ValueError("Changed measurements")
    else:
        save(p/"results.json",stats)
    return dict(trials=len(stats),board=digest(board),replayed=verify)


def grow(request,folder):
    if request!=GOAL:
        raise ValueError("Different experiment")
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",dict(operation="pandora/extrapolator.py",request=request,
                               seeds=SEEDS,ticks=TICKS,source=SOURCE.relative_to(ROOT).as_posix()))
    card=extrapolator.write(json.loads(SOURCE.read_bytes()))
    board=extrapolator.grow(card)
    save(p/"genome.json",card)
    save(p/"board.json",board)
    return run(p,board)


def verify(folder):
    p=Path(folder)
    card=json.loads((p/"genome.json").read_bytes())
    board=extrapolator.grow(card)
    if (board!=json.loads((p/"board.json").read_bytes()) or card["parent"]!=json.loads(SOURCE.read_bytes())
            or json.loads((p/"request.json").read_bytes())["request"]!=GOAL):
        raise ValueError("Changed experiment")
    return run(p,board,True)
