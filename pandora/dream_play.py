"""Inspect a single pressure under matched motor fluctuations."""
import argparse
import json
import numpy as np
from .dream_pruning import PATH, restore, quiet, DreamSleeper, dream_pruning, TOUCH, disconnect, NEW


def inspect(seed,swap,angle,trial):
    disconnect()
    record = json.loads((PATH/"fresh.json").read_bytes())
    board = dream_pruning.grow(record["genome"])
    file = PATH/"checkpoints"/f"{seed}_{swap}_288.npz"
    reference = next(x["arms"] for x in record["records"] if x["seed"]==seed and x["swap"]==swap)
    for arm in ("before","questions","dream","rotate","noise"):
        r,c = restore(board,file,DreamSleeper)
        if arm!="before":
            r = quiet(r,arm,False)
        state = r.gate.rng.bit_generator.state
        a = np.deg2rad(angle)
        r.sense((.06*np.cos(a),.06*np.sin(a)))
        request = []
        for touch in TOUCH[:2]:
            r.gate.rng.bit_generator.state = state
            needs = np.array([.9,.2] if c["target"]==0 else [.2,.9])
            request.append([r.ask(touch,needs)[1] for _ in range(trial+1)][-1])
        if angle%30==15:
            assert reference[arm]["ring"][int(angle%360//30)][trial]==2*(request[0]>0)+(request[1]>0)
        print(arm,*(f"{v:+.8f} {'inspect' if v>0 else 'skip'}" for v in request))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,choices=[s for s,_ in NEW],default=1452)
    p.add_argument("--swap",type=int,choices=(0,1),default=0)
    p.add_argument("--angle",type=float,default=15.)
    p.add_argument("--trial",type=int,choices=range(32),default=23)
    inspect(**vars(p.parse_args()))
