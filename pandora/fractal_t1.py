"""Offline rolling T1 with two plastic roots meeting at the present."""
import gzip
import json
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import torch
from mendel import fractal_t1
from volumes.forecast_tree import ForecastTree
from .octet_roll import ROOT,save
from .lobes import SEEDS

GOAL="Grow the imagination like a fractal in both directions. The stem connects to the middle"
PARENT=ROOT/"frankenbolt-tree"
TICKS=500
SIDES=("past","future")


def trial(folder,board,seed,verify):
    ring=None
    if "overlap" in board:
        from volumes.overlap import Ring
        ring=Ring(board["overlap"])
    horizon = "horizon" in board
    if horizon:
        from volumes.horizon import Present
        if "seam" in board:
            from volumes.oriented import Oriented as Present
        ring = Present(board)
    files=["pandora/fractal_t1.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs","volumes/fractal.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    spec=board["tree"]
    trees={side:ForecastTree(spec,True) for side in SIDES}
    events=[]
    with subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(obj):
            print(json.dumps(obj,allow_nan=False),file=proc.stdin,flush=True)
        send(dict(board=board,seed=seed,ticks=TICKS))
        for t in range(spec["period"],TICKS,spec["period"]):
            frame=json.loads(proc.stdout.readline())
            assert frame["t"]==t
            full,shallow={},{}
            for side,root in zip(SIDES,frame["roots"],strict=True):
                tree=trees[side]
                snapshot=json.loads(json.dumps(tree.save()))
                if ring is None:
                    control=ForecastTree(spec,True,snapshot)
                    shallow[side]=control.step(root["acceleration"])["signal"]
                if t==TICKS//2:
                    original=tree
                    trees[side]=tree=ForecastTree(spec,True,snapshot)
                frame[side]=tree.step(root["signal"])
                if t==TICKS//2:
                    assert original.step(root["signal"])==frame[side] and original.save()==tree.save()
                full[side]=frame[side]["signal"]
            events.append(frame)
            if ring is None:
                send(dict(full=full,shallow=shallow))
            elif horizon:
                args = (frame, list(full.values()), board["volume"]["body"]["drive"])
                if t == TICKS//2:
                    original_ring = ring
                    frame["checkpoint"] = json.loads(json.dumps(ring.save()))
                    ring = Present(board, frame["checkpoint"])
                overlap = frame["overlap"] = ring.step(*args)
                if t == TICKS//2:
                    assert original_ring.step(*args) == overlap and original_ring.save() == ring.save()
                send(dict(full=overlap["pulse"],probes=overlap["probes"]))
            else:
                overlap=frame["overlap"]=ring.overlap(frame["roots"],[full[k] for k in SIDES])
                if "stem_modes" in board:
                    past,future=overlap["spectra"]
                    shifted=[past[0],[-past[1][1],past[1][0]],[-v for v in past[2]]]
                    full=dict(spectra=[past,future])
                    offset=dict(spectra=[shifted,future])
                    send(dict(full=full,probes=dict(restored=full,shifted=offset,
                        projected=dict(**full,project=True),projectedShift=dict(**offset,project=True),
                        ring=overlap["pulse"],ringShift=overlap["probes"]["shifted"])))
                else:
                    send(dict(full=overlap["pulse"],probes=overlap["probes"]))
        record=json.loads(proc.stdout.readline())
        proc.stdin.close()
        if proc.wait()!=0 or record["attempts"]:raise RuntimeError("Twin failed")
    record.update(events=events,trees={k:v.save() for k,v in trees.items()})
    if horizon:
        record["present"] = ring.save()
    path=folder/f"{seed}.json.gz"
    if verify:
        with gzip.open(path,"rt") as f:
            if json.load(f)!=record:raise ValueError(path)
    else:
        with gzip.open(path,"xt") as f:json.dump(record,f,allow_nan=False)
    rows=record["rows"]
    baseline=ROOT/"frankenbolt-fractal"/f"{seed}.json.gz" if ring else PARENT/f"{seed}-plastic.json.gz"
    if "stem_modes" in board:baseline=ROOT/"frankenbolt-harmonics"/f"{seed}.json.gz"
    if horizon:
        baseline = ROOT/"frankenbolt-harmonics"/f"{seed}.json.gz"
    with gzip.open(baseline,"rt") as f:
        parent=json.load(f)["rows"][:TICKS]
    assert all(r["request"]==p["request"] for r,p in zip(rows[:26],parent[:26]))
    def column(key,data=rows):
        return np.array([r[key] for r in data])
    def rms(delta):
        return float(np.sqrt(np.mean(np.sum(delta**2,axis=1))))
    a=column("acceleration")
    extra = {}
    if horizon:
        from .horizon import evaluate
        extra = evaluate(record)
        if "seam" in board:
            from .oriented import assay
            extra["memory"] = assay(board, record)
    return dict(**extra,pulses=len(events),changed={k:sum(r[k]>1e-10 for r in record["tests"])
                for k in record["tests"][0]},
                dropped={k:sum(not r[k]["arrivals"] for r in events) for k in SIDES},
                peak_rest={k:max(r[k]["rest"] for r in events) for k in SIDES},
                past_error=rms(column("back",rows[1:])-a[:-1]),
                future_error=rms(column("forecast")[:-1]-a[1:]),
                repeat_error=rms(np.diff(a,axis=0)),
                peak_separation_mm=float(1000*np.linalg.norm(column("position")-column("position",parent),axis=1).max()))


def run(folder,verify=False):
    torch.set_num_threads(1)
    card=fractal_t1.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=fractal_t1.grow(card)
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:raise ValueError(path)
        else:save(path,value)
    check("request",dict(request=GOAL,operation="pandora/fractal_t1.py",body="simulated T1",seeds=list(SEEDS),ticks=TICKS))
    check("genome",card)
    check("board",board)
    with ThreadPoolExecutor(3) as pool:
        results=dict(zip(map(str,SEEDS),pool.map(lambda s:trial(folder,board,s,verify),SEEDS)))
    check("results",results)
    return dict(replayed=verify,results=results)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
