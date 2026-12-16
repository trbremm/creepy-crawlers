"""Compare matched temporal forks in the rolling twin."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import torch
from mendel import horizon
from .fractal_t1 import ROOT,SEEDS,TICKS,save,trial

GOAL="Go ahead with the updated concepts of project horizon"


def run(folder,verify=False):
    torch.set_num_threads(1)
    card=horizon.write(json.loads((ROOT/"frankenbolt-harmonics/genome.json").read_bytes()))
    board=horizon.grow(card)
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:raise ValueError(path)
        else:save(path,value)
    check("request",dict(request=GOAL,operation="pandora/horizon.py",body="simulated T1",seeds=list(SEEDS),ticks=TICKS))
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

def evaluate(record):
    import numpy as np
    stats = {}
    for gap in record["gaps"]:
        a,b,f,r,y = (np.array([row[k] for row in gap["pairs"]])
                     for k in ("left","right","forward","backward","target"))
        estimates = dict(left=a,right=b,mean=(a+b)/2,forward=f,reverse=r,
                         both=(f+r)/2,shift=(f+np.roll(r,len(r)//2,axis=0))/2,zero=0)
        stats[str(gap["lag"])] = {k:float(np.mean(np.sum((v-y)**2,axis=1))**.5)
                                  for k,v in estimates.items()}
    events = record["events"]
    matches = [m for e in events for m in e["overlap"]["matches"]]
    keys = [(m["start"],m["depth"]) for m in matches]
    assert len(set(keys)) == len(keys)
    assert all(m["end"]+m["start"]==2*m["target"] for m in matches)
    assert all(t["restored"]==0 for t in record["tests"])
    return dict(blind=stats, matches=len(matches), rest=events[-1]["overlap"]["rest_rms"],
                median_mm_s={k:float(1000*np.median([t[k] for t in record["tests"]]))
                             for k in record["tests"][0]})
