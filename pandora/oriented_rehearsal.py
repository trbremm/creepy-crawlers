"""Read the same eight imagined associations through different joins."""
import json,gzip
from pathlib import Path
import numpy as np
from mendel import oriented_rehearsal
from volumes.oriented_rehearsal import Opposed
from .self_rehearsal import ROOT,SOURCE,SEEDS,ORDERS,Chain,identify,save,mean_error,N

GOAL="Do it. See if oriented deformation lets him learn from his imagination without losing D."
PARENT=ROOT/"frankenbolt-self-rehearsal"
MODES=("taught","imagined","even","quarter","overlap","reversed")


def trial(board,events,parent):
    base=Chain(board)
    for event in events:base.experience(event)
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    order=ORDERS[parent["order"]]
    for i in order:base.rehearse(cues[i])
    bank=np.array([base.source.read(c) for c in cues])
    def label(v):return "ABCD?"[identify(v,bank)]
    base.start(cues[0])
    start=base.trace.copy()
    prefix="".join(label(base.advance()[1]) for _ in range(3))
    assert prefix==parent["arms"]["frozen"]["prefix"]
    d=base.trace.copy()
    material=Opposed(board)
    material.transplant(base)
    replay=Opposed(board)
    replay.transplant(base)
    external=base.links.copy()
    material.trace=d.copy()
    generated=""
    target=[]
    for i in range(N):
        trace=material.trace.copy()
        k,v,_=material.step("imagined")
        material.write_face(trace,k,material.seam["normals"][1])
        replay.write_face(trace,k,replay.seam["normals"][0])
        shared,_=base.advance(learn=True)
        np.testing.assert_allclose(shared,k,atol=1e-8,rtol=0)
        target.append(k)
        generated+=label(v)
    assert generated==parent["arms"]["eight"]["generated"]
    np.testing.assert_array_equal(material.links,replay.links)
    np.testing.assert_array_equal(material.bend,-replay.bend)
    retained_error=float(np.max(abs(material.links+material.bend-external)))
    assert retained_error<1e-12
    target=np.asarray(target)
    result={}
    for arm in MODES:
        mode,sign=("overlap",-1) if arm=="reversed" else (arm,1)
        h=Opposed(board)
        h.transplant(material)
        assert not h.trace.any() and not h.source.tissue.active.any()
        h.start(cues[0])
        weights=[]
        labels=""
        keys=[]
        if arm=="overlap":
            replay.start(cues[0])
        for i in range(3+N):
            k,v,w=h.step(mode,sign)
            if arm=="overlap":
                back=replay.step("overlap",-1)
                np.testing.assert_array_equal(k,back[0])
                np.testing.assert_array_equal(v,back[1])
            weights.append(w)
            labels+=label(v)
            keys.append(k)
        if arm in ("imagined","taught"):
            old=parent["arms"]["eight" if arm=="imagined" else "frozen"]
            assert labels==old["prefix"]+old["after"][:N]
        h.trace=d+.1*start
        noisy=[h.step(mode,sign)[0] for _ in range(N)]
        result[arm]=dict(prefix=labels[:3],after=labels[3:],weights=weights,
            correct=labels[:3]=="".join("ABCD"[i] for i in order[1:]),
            d=labels[2]=="D",complete=labels[3:]==generated and "?" not in generated,
            error=mean_error(keys[3:],target),disturbed=mean_error(noisy,target))
    return dict(window=parent["window"],order=parent["order"],seed=parent["seed"],
                original=parent["correct"],generated=generated,max_drift=retained_error,arms=result)


def summarize(rows):
    results={}
    for name in MODES:
        trials=[r["arms"][name] for r in rows]
        results[name]=dict(n=len(rows),prefix=sum(t["correct"] for t in trials),
           D=sum(t["d"] for t in trials),continuation=sum(t["complete"] for t in trials),
           both=sum(t["complete"] and t["correct"] for t in trials),
           median_error=float(np.median([t["error"] for t in trials])),
           disturbed=float(np.median([t["disturbed"] for t in trials])),
           improved=sum(t["disturbed"]<r["arms"]["taught"]["disturbed"] for t,r in zip(trials,rows)))
    return results


def run(folder,verify=False):
    card=oriented_rehearsal.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=oriented_rehearsal.grow(card)
    def check(file,value):
        if verify:
            if value!=json.loads((folder/file).read_bytes()):raise ValueError(file)
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/oriented_rehearsal.py",
          body="isolated T1 histories",seeds=list(SEEDS)))
    check("genome.json",card)
    check("board.json",board)
    rows=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        trials=[]
        for parent in json.loads((PARENT/f"{seed}.json").read_bytes()):
            i=parent["window"]
            trials.append(trial(board,events[i:i+4],parent))
        check(f"{seed}.json",trials)
        rows.extend(trials)
        print(seed,len(rows),flush=True)
    good=[r for r in rows if r["original"]]
    assert len(rows)==96 and len(good)==66
    results=dict(all=summarize(rows),correct=summarize(good))
    check("results.json",results)
    return dict(replayed=verify,cases=len(rows))


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
