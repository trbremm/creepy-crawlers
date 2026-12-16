"""Velocity is a state estimate. Simulator truth is evaluation-only."""
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import numpy as np
from mendel import inertial_lobes
from . import lobes
from .octet_roll import SOURCE, ROOT, save

GOAL="Velocity should not be a sense, it should be inferred. We have numerical integration in the shelves"
COLUMNS=lobes.COLUMNS.copy()
COLUMNS[2:4]=["estimate_x","estimate_y"]
COLUMNS.extend(["truth_vx","truth_vy"])


def worker(board,mode,seed,noise):
    cmd=["node","--permission","--allow-fs-read=pandora/inertial_lobes.mjs",
         "--allow-fs-read=volumes/inertial_lobes.mjs","--allow-fs-read=volumes/lobes.mjs",
         "--allow-fs-read=docs/sphero/twin.mjs","pandora/inertial_lobes.mjs"]
    proc=subprocess.run(cmd,cwd=ROOT,input=json.dumps(dict(board=board,mode=mode,seed=seed,
                        noise=noise,ticks=lobes.TICKS)),text=True,stdout=subprocess.PIPE,check=True)
    data=json.loads(proc.stdout)
    if data["attempts"]:
        raise RuntimeError("Unexpected network attempt")
    return data


def trial(folder,board,case,verify):
    mode,seed,noise=case
    rows=worker(board,*case)["rows"]
    key=f"{mode}-{seed}-{noise}"
    path=folder/(key+".json.gz")
    if verify:
        with gzip.open(path,"rt") as f:
            if json.load(f)!=rows:
                raise ValueError(f"Replay mismatch {key}")
    else:
        with gzip.open(path,"xt",compresslevel=3) as f:
            json.dump(rows,f,allow_nan=False)
    a=np.asarray(rows)
    stats=lobes.measure(a[:,:16])
    # Independent reference, never available at the motor port.
    reference=np.cumsum(a[1:,4:6]*.02,axis=0)
    np.testing.assert_allclose(a[1:,2:4],reference,atol=1e-12,rtol=0)
    error=np.linalg.norm(a[:,2:4]-a[:,16:],axis=1)*1000
    if not noise and error.max()>1e-8:
        raise ValueError("Inertial drift in clean trial")
    if mode in ("silent","accel"):
        with gzip.open(ROOT/"frankenbolt-lobes"/path.name,"rt") as f:
            prior=np.asarray(json.load(f))
        np.testing.assert_array_equal(a[:,:2],prior[:,:2])
        np.testing.assert_array_equal(a[:,4:16],prior[:,4:16])
    stats.update(rms_mm_s=float(np.sqrt(np.mean(error**2))),end_error_mm_s=float(error[-1]))
    print(key,round(stats["path_mm"],1),round(stats["rms_mm_s"],2),flush=True)
    return key,stats


def evaluate(p,board,verify=False):
    check=worker(board,"check",13,1)
    with ThreadPoolExecutor(4) as pool:
        results=dict(pool.map(lambda c:trial(p,board,c,verify),lobes.cases()))
    if verify:
        if results!=json.loads((p/"results.json").read_bytes()):
            raise ValueError("Result mismatch")
    else:
        save(p/"results.json",results)
    return dict(trials=len(results),probe=check,replayed=verify)


def grow(request,folder):
    if request not in (GOAL,lobes.GOAL):
        raise ValueError("Different experiment")
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",dict(operation="pandora/inertial_lobes.py",request=request,
         columns=COLUMNS,seeds=lobes.SEEDS,ticks=lobes.TICKS,source=SOURCE.relative_to(ROOT).as_posix()))
    card=json.loads(SOURCE.read_bytes())
    board=inertial_lobes.grow(card)
    save(p/"genome.json",card)
    save(p/"board.json",board)
    return evaluate(p,board)


def verify(folder):
    p=Path(folder)
    card=json.loads((p/"genome.json").read_bytes())
    board=inertial_lobes.grow(card)
    if (board!=json.loads((p/"board.json").read_bytes()) or card!=json.loads(SOURCE.read_bytes())
            or json.loads((p/"request.json").read_bytes())["request"] not in (GOAL,lobes.GOAL)):
        raise ValueError("Changed experiment")
    return evaluate(p,board,True)
