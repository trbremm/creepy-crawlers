"""Run T1's curved tree across a narrow forecast/return pipe."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import subprocess
import numpy as np
import torch
from mendel import tree_t1
from volumes.forecast_tree import ForecastTree
from .octet_roll import ROOT,save
from .lobes import SEEDS,TICKS

PARENT=ROOT/"frankenbolt-imagination"
GOAL="Run it in t1"


def trial(p,board,seed,mode,verify):
    files=["pandora/tree_t1.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    tree=ForecastTree(board["tree"],mode!="elastic")
    events=[]
    with subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(obj):
            print(json.dumps(obj,allow_nan=False),file=proc.stdin,flush=True)
        send(dict(board=board,seed=seed,cut=mode=="cut",ticks=TICKS))
        for t in range(0,TICKS,board["tree"]["period"]):
            frame=json.loads(proc.stdout.readline())
            assert frame["t"]==t
            if t==TICKS//2:
                checkpoint=json.loads(json.dumps(tree.save()))
                original=tree
                tree=ForecastTree(board["tree"],mode!="elastic",checkpoint)
            output=tree.step(frame["forecast"])
            if t==TICKS//2:
                assert output==original.step(frame["forecast"]) and tree.save()==original.save()
            events.append(frame|output)
            send(dict(signal=output["signal"]))
        data=json.loads(proc.stdout.readline())
        proc.stdin.close()
        if proc.wait()!=0 or data["attempts"]:
            raise RuntimeError("Twin failed")
    rows=data["rows"]
    if mode=="cut":
        with gzip.open(PARENT/f"{seed}.json.gz","rt") as f:
            if rows!=json.load(f)["lives"]:
                raise ValueError("Mismatch with disconnected parent")
    record=dict(events=events,rows=rows,checkpoint=checkpoint,final=tree.save())
    path=p/f"{seed}-{mode}.json.gz"
    if verify:
        with gzip.open(path,"rt") as f:
            if json.load(f)!=record:
                raise ValueError(path)
    else:
        with gzip.open(path,"xt") as f:
            json.dump(record,f,allow_nan=False)
    positions=np.array([[.15,.09]]+[r['position'] for r in rows])
    stats=dict(path_mm=float(1000*np.linalg.norm(np.diff(positions,axis=0),axis=1).sum()),
               net_mm=float(1000*np.linalg.norm(positions[0]-positions[-1])),
               dropped=sum(not r['arrivals'] for r in events),
               correct=sum(r['arrivals']==[r['address']] for r in events),
               peak_rest=max(r['rest'] for r in events))
    print(seed,mode,stats,flush=True)
    return stats,np.array([r['request'] for r in rows]),np.array([r['forecast'] for r in events])


def run(p,board,verify=False):
    torch.set_num_threads(1)
    results={}
    with ThreadPoolExecutor(3) as pool:
        for seed in SEEDS:
            modes=["plastic","elastic","cut"]
            group=dict(zip(modes,pool.map(lambda m:trial(p,board,seed,m,verify),modes)))
            results[str(seed)]={m:g[0] for m,g in group.items()}
            for m in modes[1:]:
                for j,label in [(1,"motor"),(2,"imagination")]:
                    diff=np.linalg.norm(group["plastic"][j]-group[m][j],axis=1)
                    changed=np.flatnonzero(diff>1e-10)
                    group[m][0][label+"_first_difference_s"]=float(changed[0]*(.02 if j==1 else .5)) if len(changed) else None
    if verify:
        if results!=json.loads((p/"results.json").read_bytes()):raise ValueError("Different results")
    else:save(p/"results.json",results)
    return dict(replayed=verify,cases=len(results)*3)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",dict(request=request,operation="pandora/tree_t1.py",body="simulated T1",seeds=SEEDS))
    card=tree_t1.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=tree_t1.grow(card)
    save(p/"genome.json",card)
    save(p/"board.json",board)
    return run(p,board)


def verify(folder):
    p=Path(folder)
    card=json.loads((p/"genome.json").read_bytes())
    board=tree_t1.grow(card)
    if card["parent"]!=json.loads((PARENT/"genome.json").read_bytes()) or board!=json.loads((p/"board.json").read_bytes()):
        raise ValueError("Changed board")
    return run(p,board,True)
