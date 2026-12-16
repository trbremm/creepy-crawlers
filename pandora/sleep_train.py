"""Run live temporal twins. Save inspection checkpoints before and after the wake interval."""
import copy
import json
import sys
import tempfile
from pathlib import Path
import numpy as np
from .grain import ROOT
from .glands import dock_rows, recover
from .recurrence import background
from .reinforcers import attempt, schedule
from .return_play import load
from volumes.recurrence import Recurrence, DELAY
from volumes.endurance import Texture
from mendel import oriented

OUT = ROOT/"frankenbolt-sleep"
FOUNDERS = ((903,0),(906,0),(913,1),(916,1),(1201,0),(1202,0),(1203,1),(1204,1))


def disconnect():
    def block(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise RuntimeError(event)
    sys.addaudithook(block)
    assert not any(n.startswith(("pandora.hive","agent_shelf","openai")) for n in sys.modules)


def board_checked():
    board, lives = load()
    genome = json.loads((ROOT/"frankenbolt-return/result/genome.json").read_bytes())
    assert oriented.grow(genome) == board
    return board, {l["course"]["seed"]:l for l in lives if l["course"]["arm"]=="time"}


def train(folder, founders=FOUNDERS, recipe=None, *, continuation=None):
    import torch
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    disconnect()
    board, originals = board_checked()
    if recipe is not None:
        if continuation is None:
            from mendel.disagreement import grow
            from volumes.disagreement import Witness
        else:
            from mendel.sleep_split import grow
            from volumes.sleep_split import Recorder as Witness
        developed = grow(recipe)
        assert {k:v for k,v in developed.items() if k!="quiet"}==board
    rows, readers, plans = [], [], []
    with tempfile.TemporaryDirectory() as temp:
        for parent in dock_rows(board,Path(temp),False,founders):
            for swap in (0,1):
                b,g,c = copy.deepcopy(parent)
                c["swap"] = swap
                plan = list(schedule(c["seed"]))
                if continuation is not None:
                    plan.extend(continuation.extra(c["seed"]))
                if swap:
                    plan = [(1-j if j<2 else j,*rest) for j,*rest in plan]
                rows.append((b,g,c))
                plans.append(plan)
                readers.append(Recurrence(g,"time") if recipe is None else
                               Witness(g,developed["quiet"]["dispute"]))
    texture = Texture([c["seed"] for _,_,c in rows])
    transit = np.zeros((len(rows),DELAY,2,2))
    for i in range(len(plans[0])):
        if i%48==0:
            print("Visit",i,flush=True)
        loss = texture.approach([True]*len(rows))
        for (_,_,c),r in zip(rows,readers):
            r.sense(background(c["target"], i>=144 if i<288 else continuation.second(i)))
        events = [attempt(row,r,p[i],v) for row,r,p,v in zip(rows,readers,plans,loss,strict=True)]
        after = texture.finish([int(not e["delivered"]) for e in events])
        for n,((_,g,c),r,e,a) in enumerate(zip(rows,readers,events,after)):
            start,before,mid,end = (np.array(e[k]) for k in ("start","before","immediate","final"))
            rested = recover(before,mid,end,e["bored"]-a,False,False)
            g.settle(before,mid,end,float(a),rested)
            slot = transit[n,i%DELAY]
            fields = r.advance(slot if i>=DELAY else None)
            slot[:] = start,rested
            seed = c["seed"]
            if seed in originals and not c["swap"]:
                ref = originals[seed]["training"][i]
                assert e["request"] == ref["request"] and fields == ref["fields"], (seed,i)
            if i in (287,len(plans[0])-1) or (i==239 and recipe is None):
                np.savez_compressed(folder/f"{seed}_{c['swap']}_{i+1}.npz",
                    course=json.dumps(c),rng=json.dumps(g.rng.bit_generator.state),
                    stationary=g.stationary,**{k:getattr(r,k) for k in r.state})


if __name__=="__main__":
    path = OUT/"checkpoints"
    path.mkdir(exist_ok=True)
    train(path)
