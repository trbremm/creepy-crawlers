"""Calibrate secretion against the next bodily sensation on the endurance strip."""
import copy
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from .grain import ROOT, crossing, checkpoint, save
from .endurance import batch, visit, DEMANDS

GOAL = "We need volumetric glands!!!"
CONTEXT = "Those feelings should be self tuneable"
SPAN = 32


def dock_rows(board, temp, resume, founders_by_target=((903,0),(906,0),(913,1),(916,1))):
    import numpy as np
    from volumes.grain import Grain
    from volumes.glands import Glands
    from volumes.endurance import Texture
    rows = []
    for seed, target in founders_by_target:
        body, gate = Grain(board,seed), Glands(board,seed+1100)
        if not resume:
            for _ in range(10):
                crossing(body,9,9,-1,target,"live")
        checkpoint(temp/f"base{seed}.npz",body,resume)
        rows.append((body,gate,dict(seed=seed,side=-1,target=target,useful=0,variety=True)))
    if not resume:
        texture = Texture([c["seed"] for _,_,c in rows])
        plans = [np.random.default_rng(c["seed"]+300) for _,_,c in rows]
        for _ in range(8):
            for codes in zip(*(p.permutation(12) for p in plans)):
                batch(rows,texture,[(int(k%3),(.88,.4) if k<6 else (.4,.88)) for k in codes],
                      [bool((k//3)%2) for k in codes],["long"]*len(rows),True)
    return rows


def founders(board, temp, resume):
    rows = dock_rows(board, temp, resume)
    children = []
    for row in rows:
        for lasting in (False,True):
            for refreshing in (False,True):
                for plastic in (False,True):
                    b,g,c = copy.deepcopy(row)
                    c.update(lasting=lasting,refreshing=refreshing,plastic=plastic)
                    children.append((b,g,c))
    return children


def fork(row, boredom):
    b,g,c = row
    bs,gs = b.rng.bit_generator.state,g.rng.bit_generator.state
    tests = {}
    for cut in ("long","fixed","strain","interest","mean","near"):
        decisions = []
        for cue,needs in [(0,n) for n in DEMANDS]+[(1,DEMANDS[0]),(2,DEMANDS[1])]:
            b.rng.bit_generator.state,g.rng.bit_generator.state = bs,gs
            e = visit(row,cue,needs,float(boredom),float(cut!="near"),cut)
            decisions.append(int(bool(e["delivered"])))
        tests[cut] = decisions
    b.rng.bit_generator.state,g.rng.bit_generator.state = bs,gs
    return dict(tests=tests,fluid=g.fluid.tolist(),release=g.release.tolist(),
                gain=g.sensitivity(None).tolist())


def recover(before, mid, end, change, lasting, refreshing):
    import numpy as np
    return np.maximum(0.,end+(.5 if lasting else -.5)*(mid-before)
                      -(.24 if refreshing else 0.)*max(0.,change))


def worker(temp, resume):
    import numpy as np
    import torch
    attempts = []
    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    from volumes.endurance import Texture
    rows = founders(json.loads((temp/"board.json").read_bytes()),temp,resume)
    lives = [dict(course=c,training=[],probes={}) for _,_,c in rows]
    texture = Texture([c["seed"] for _,_,c in rows])
    repeated = [True]*len(rows)
    for i in range(SPAN if resume else 0,2*SPAN+1):
        if i==SPAN:
            for n,(b,g,c) in enumerate(rows):
                file = temp/f"gate{n}.npz"
                if resume:
                    with np.load(file,allow_pickle=False) as cp:
                        g.tissue.rest[:] = cp["body"]
                        g.interest.rest[:] = cp["interest"]
                        g.release[:] = cp["release"]
                        g.fluid[:] = cp["fluid"]
                        b.rng.bit_generator.state = json.loads(str(cp["bs"]))
                        g.rng.bit_generator.state = json.loads(str(cp["gs"]))
                else:
                    np.savez(file,body=g.tissue.rest,interest=g.interest.rest,
                             release=g.release,fluid=g.fluid,bs=json.dumps(b.rng.bit_generator.state),
                             gs=json.dumps(g.rng.bit_generator.state))
        if i in (0,SPAN,2*SPAN):
            for life,row,loss in zip(lives,rows,texture.approach(repeated),strict=True):
                life["probes"][str(i)] = fork(row,loss)
        if i==2*SPAN:
            break
        case = [(0,DEMANDS[0]),(2,DEMANDS[1]),(0,DEMANDS[1]),(1,DEMANDS[0])][i%4]
        events = batch(rows,texture,[case]*len(rows),repeated,["long"]*len(rows))
        for (_,g,c),life,e in zip(rows,lives,events,strict=True):
            before,mid,end = (np.array(e[k]) for k in ("before","immediate","final"))
            lasting = c["lasting"] != (i>=SPAN)
            refreshing = c["refreshing"] != (i>=SPAN)
            rested = recover(before,mid,end,e["bored"]-e["after"],lasting,refreshing)
            g.settle(before,mid,end,e["after"],rested,c["plastic"])
            e.update(rested=rested.tolist(),gain=g.sensitivity(None).mean(axis=1).tolist())
            life["training"].append(e)
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Disconnection failed")
    (temp/("tail.json" if resume else "full.json")).write_text(json.dumps(lives,allow_nan=False))


def assess(lives):
    import numpy as np
    summary = {}
    for age in (SPAN,2*SPAN):
        for lasting in (False,True):
            for refreshing in (False,True):
                group = [r for r in lives if (r["course"]["lasting"] != (age>SPAN))==lasting
                         and (r["course"]["refreshing"] != (age>SPAN))==refreshing]
                out = {}
                for plastic in (True,False):
                    subset = [r for r in group if r["course"]["plastic"]==plastic]
                    probes = [r["probes"][str(age)] for r in subset]
                    events = [e for r in subset for e in r["training"][age-SPAN:age]]
                    out["live" if plastic else "fixed"] = dict(
                        gain=np.mean([p["gain"] for p in probes],axis=(0,2)).round(4).tolist(),
                        cost=round(float(np.mean([sum(x*x for x in e["rested"]) for e in events])),5),
                        continue_counts={k:np.sum([p["tests"][k] for p in probes],axis=0).tolist()
                                         for k in probes[0]["tests"]})
                summary[f"{age}-"+("lasting" if lasting else "passing")
                        +("-refresh" if refreshing else "-cosmetic")] = out
    return summary


def run(folder,verify):
    from mendel import oriented
    parent=ROOT/"frankenbolt-grain/strip"
    card=json.loads((parent/"genome.json").read_bytes())
    board=oriented.grow(card)
    if board!=json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Changed founder")
    request=dict(request=GOAL,context=CONTEXT,operation="pandora/glands.py",body="simulated T1 strip",
                 need="Tune strain and boredom from later recovery",
                 missing=["learned horizon timing","subjective boredom","physical transfer"])
    with tempfile.TemporaryDirectory() as name:
        temp=Path(name)
        save(temp/"board.json",board)
        for part in ("full","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora.glands",name,part],cwd=ROOT,check=True)
        lives=json.loads((temp/"full.json").read_bytes())
        tails=json.loads((temp/"tail.json").read_bytes())
        for a,b in zip(lives,tails,strict=True):
            if dict(a,training=a["training"][SPAN:],probes={str(t):a["probes"][str(t)] for t in (SPAN,2*SPAN)})!=b:
                raise RuntimeError("Restart diverged")
        scores=assess(lives)
        for key,value in (("request",request),("genome",card),("board",board),("results",scores)):
            path=folder/(key+".json")
            if verify:
                if json.loads(path.read_bytes())!=value:
                    raise ValueError(path)
            else:
                save(path,value)
        archive=folder/"lives.json.gz"
        if verify:
            if json.loads(gzip.decompress(archive.read_bytes()))!=lives:
                raise ValueError(archive)
        else:
            archive.write_bytes(gzip.compress(json.dumps(lives,allow_nan=False).encode(),mtime=0))
        return dict(replayed=verify,restarts=len(lives),conditions=len(scores))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail")
