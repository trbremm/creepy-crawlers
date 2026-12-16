"""Reciprocal reactivation on the existing paired T1 histories."""
from pathlib import Path
import gzip,json
import numpy as np
from mendel import reciprocal
from volumes.reciprocal import Loop
from .octet_roll import ROOT,save
from .lobes import SEEDS

GOAL="Yes! Do it"
PARENT=ROOT/"frankenbolt-recollection"
SOURCE=ROOT/"frankenbolt-echo"
EPS=1e-12
ARMS=("single","delayed","both","noRecall","cut","cutAfter","noLaunch","rotation")


def run_arm(board,trained,mode):
    h=Loop(board)
    h.transplant(trained)
    assert not h.source.tissue.active.any() and not h.observer.sheet.active.any()
    if mode=="rotation":
        # Rotate only source content, leaving the observer and cue unchanged.
        h.source.tissue.rest[:]=np.roll(h.source.tissue.rest,7,axis=2)
    if mode!="noLaunch":h.launch()
    start=h.wave.tolist()
    trace=[]
    for i in range(8):
        if i==4:
            old=h
            h=Loop(board)
            h.transplant(old)
            h.wave=np.array(json.loads(json.dumps(old.wave.tolist())))
        cut=mode=="cut" or (mode=="cutAfter" and i>0)
        wave=h.step(cut)
        if i>=4:np.testing.assert_array_equal(wave,old.step(cut))
        trace.append(wave.tolist())
    return dict(start=start,trace=trace)


def pair(board,events):
    rows=[]
    for j in (0,1):
        chosen=events[j]
        cue={k:chosen[k] for k in ("history","action")}
        base=Loop(board)
        for e in events[:2]:base.experience(e)
        target=base.source.read(cue)
        result={"target":target}
        for mode in ARMS:
            trained=Loop(board)
            trained.transplant(base)
            if mode=="both":trained.recall(events[1-j])
            if mode!="noRecall":trained.recall(cue)
            if mode=="delayed":
                for e in events[2:]:trained.experience(e)
                result["delayedTarget"]=trained.source.read(cue)
            if mode=="rotation":
                rotated=Loop(board)
                rotated.transplant(trained)
                rotated.source.tissue.rest[:]=np.roll(rotated.source.tissue.rest,7,axis=2)
                result["rotatedTarget"]=rotated.source.read(cue)
            result[mode]=run_arm(board,trained,mode)
        assert result["single"]["start"]==result["rotation"]["start"]
        assert result["single"]["trace"][0]==result["cutAfter"]["trace"][0]
        rows.append(result)
    return rows


def summarize(records):
    out={}
    for mode in ARMS:
        key={"delayed":"delayedTarget","rotation":"rotatedTarget"}.get(mode,"target")
        y=np.array([[r[key] for r in p] for p in records])
        out[mode]={}
        for lag in (1,2,8):
            x=np.array([[r[mode]["trace"][lag-1] for r in p] for p in records])
            norm=lambda v:np.linalg.norm(v,axis=-1)
            live=norm(x)>EPS
            def match(dist):
                return int(np.sum(np.all(live & (dist(x,y)+EPS<dist(x,y[:,::-1])),axis=1)))
            out[mode][str(lag)]=dict(active=int(live.sum()),
                signed=match(lambda a,b:norm(a-b)),
                axis=match(lambda a,b:np.minimum(norm(a-b),norm(a+b))),
                inverted=int(np.sum(live & (np.sum(x*y,axis=-1)<0))),
                median=float(np.median(norm(x))))
    return out


def run(folder,verify=False):
    card=reciprocal.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=reciprocal.grow(card)
    def check(file,value):
        if verify:
            if value!=json.loads((folder/file).read_bytes()):raise ValueError(file)
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/reciprocal.py",
        context="Can remembering that he remembered something itself trigger another recollection?",
        body="fixed T1 histories"))
    check("genome.json",card)
    check("board.json",board)
    records=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        pairs=[pair(board,events[i:i+5]) for i in range(len(events)-4)]
        check(f"{seed}.json",pairs)
        records.extend(pairs)
    results=summarize(records)
    check("results.json",results)
    return dict(replayed=verify,pairs=len(records),single=results["single"])


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
