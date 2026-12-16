"""Free-running shoebox comparison. No device or model calls."""
import gzip
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from mendel import lobes
from volumes.octets import Chain
from .octet_roll import SOURCE, ROOT, save, digest

GOAL="Build it with two lobes and explore different connection arrangements to the senses. Use simulation with noise and just let it be and see what happens in each case"
SEEDS=(11,29,47)
TICKS=1500
COLUMNS="x y vx vy ax ay left_x left_y right_x right_y intent_x intent_y allowed delivered heading impacts".split()


def worker(board,**args):
    cmd=["node","--permission","--allow-fs-read=pandora/lobes.mjs",
         "--allow-fs-read=volumes/lobes.mjs","--allow-fs-read=docs/sphero/twin.mjs","pandora/lobes.mjs"]
    proc=subprocess.run(cmd,cwd=ROOT,input=json.dumps(dict(board=board,**args)),text=True,
                        stdout=subprocess.PIPE,check=True)
    data=json.loads(proc.stdout)
    if data["attempts"]:
        raise RuntimeError("Unexpected network attempt")
    return data


def check(board):
    signals=np.random.default_rng(42).normal(0,.35,(128,2)).tolist()
    result=worker(board,seed=13,noise=1,probe=signals)
    h=Chain([board["volume"]]*32)
    expected=[h.step(v)[-1] for v in signals]
    error=float(np.max(np.abs(np.subtract(result["reference"],expected))))
    if error>1e-8:
        raise ValueError(f"Different tissue response {error}")
    return error


def measure(rows):
    a=np.asarray(rows)
    if a.shape!=(TICKS,len(COLUMNS)) or not np.isfinite(a).all():
        raise ValueError("Invalid trace")
    np.testing.assert_array_equal(a[:,12],a[:,13])
    pos=a[:,:2]
    steps=np.diff(pos,axis=0,prepend=[[.15,.09]])
    speed=np.linalg.norm(steps,axis=1)*50000
    delta=pos[-1]-[.15,.09]
    late=a[500:]
    left,right=late[:,6:8],late[:,8:10]
    intent=late[:,10:12]
    align=float(np.sum(left*right)/max(1e-12,np.linalg.norm(left)*np.linalg.norm(right)))
    return dict(path_mm=float(speed.sum()*.02),net_mm=float(np.linalg.norm(delta)*1000),
                delta_mm=(1000*delta).tolist(),contacts=int(a[-1,-1]),alignment=align,
                late_speed_mm_s=float(speed[500:].mean()),
                reversals=float(np.mean((intent[:-1]*intent[1:]).sum(1)<0)),
                peak_mm_s=float(speed.max()),final_5s_mm=float(speed[-250:].sum()*.02))


def cases():
    return [(name,s,1) for name in lobes.ROUTES for s in SEEDS]+[(name,11,0) for name in lobes.ROUTES]


def trial(folder,board,case,verify=False):
    mode,seed,noise=case
    result=worker(board,mode=mode,seed=seed,noise=noise,ticks=TICKS)
    rows=result["rows"]
    stats=measure(rows)
    key=f"{mode}-{seed}-{noise}"
    path=folder/(key+".json.gz")
    if verify:
        with gzip.open(path,"rt") as f:
            if json.load(f)!=rows:
                raise ValueError(f"Replay mismatch {key}")
    else:
        with gzip.open(path,"xt",compresslevel=3) as f:
            json.dump(rows,f,allow_nan=False)
    print(key,round(stats["path_mm"],1),round(stats["alignment"],3),stats["contacts"],flush=True)
    return key,stats


def grow(request,folder):
    if request!=GOAL:
        raise ValueError("Different experiment")
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",dict(operation="pandora/lobes.py",request=request,columns=COLUMNS,
                               seeds=SEEDS,ticks=TICKS,source=SOURCE.relative_to(ROOT).as_posix()))
    card=json.loads(SOURCE.read_bytes())
    board=lobes.grow(card)
    save(p/"genome.json",card)
    save(p/"board.json",board)
    error=check(board)
    print("Maximum reference error",error,flush=True)
    with ThreadPoolExecutor(4) as pool:
        results=dict(pool.map(lambda c:trial(p,board,c),cases()))
    save(p/"results.json",results)
    return dict(trials=len(results),error=error,board=digest(board))


def verify(folder):
    p=Path(folder)
    def read(name):
        return json.loads((p/(name+".json")).read_bytes())
    board=lobes.grow(read("genome"))
    if (board!=read("board") or read("request")["request"]!=GOAL
            or read("genome")!=json.loads(SOURCE.read_bytes())):
        raise ValueError("Different genome or experiment")
    error=check(board)
    results=read("results")
    with ThreadPoolExecutor(4) as pool:
        for key,stats in pool.map(lambda c:trial(p,board,c,True),cases()):
            if stats!=results[key]:
                raise ValueError(key)
    return dict(verified=len(cases()),max_error=error)
