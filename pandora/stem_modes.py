"""Run stem interference in the same noisy T1 lives."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import torch
from mendel import stem_modes
from .fractal_t1 import ROOT,SEEDS,TICKS,save,trial

GOAL="Hm... Or if the harmonics should be in the stem"


def run(folder,verify=False):
    torch.set_num_threads(1)
    card=stem_modes.write(json.loads((ROOT/"frankenbolt-harmonics/genome.json").read_bytes()))
    board=stem_modes.grow(card)
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:raise ValueError(path)
        else:save(path,value)
    check("request",dict(request=GOAL,operation="pandora/stem_modes.py",body="simulated T1",seeds=list(SEEDS),ticks=TICKS))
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
