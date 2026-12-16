"""Paired order reversal on recorded T1 harmonic interactions."""
from pathlib import Path
import gzip,json
import numpy as np
from mendel import recall_chain
from volumes.recall_chain import Chain
from .reciprocal import ROOT,SOURCE,SEEDS,EPS,save,Loop

GOAL="Fascinating. Move on"
PARENT=ROOT/"frankenbolt-recursive"
ORDERS=((0,1,2,3),(0,2,1,3))


def identify(x,bank):
    if np.linalg.norm(x)<=EPS:return -1
    distances=np.linalg.norm(bank-x,axis=1)
    first,second=np.argsort(distances)[:2]
    return int(first) if distances[second]-distances[first]>EPS else -1


def trial(board,events):
    base=Loop(board)
    for event in events:base.experience(event)
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    vectors=np.array([base.source.read(c) for c in cues])
    keys=np.array([base.source.tissue.key(**c) for c in cues])
    trained=[]
    for order in ORDERS:
        h=Chain(board)
        h.transplant(base)
        for i in order:h.rehearse(cues[i])
        trained.append(h)
    np.testing.assert_array_equal(trained[0].source.tissue.rest,trained[1].source.tissue.rest)

    def test(src,donor,check=False):
        h=Chain(board)
        h.transplant(src)
        h.links[:]=donor.links
        if check:
            silent=h.advance()
            assert not any(np.any(v) for v in silent)
            h.links.fill(0)
            h.start(cues[0])
            assert not any(np.any(v) for v in h.advance())
            h.links[:]=donor.links
        h.start(cues[0])
        result=[]
        for step in range(5):
            if step==1 and check:
                old=h
                h=Chain(board)
                h.transplant(old)
                h.links[:]=old.links
                h.trace[:]=old.trace
            k,v=h.advance()
            if step>=1 and check:
                k2,v2=old.advance()
                np.testing.assert_array_equal(k,k2)
                np.testing.assert_array_equal(v,v2)
            result.append(dict(contact=identify(k,keys),content=identify(v,vectors),vector=v.tolist(),
                               activity=float(np.linalg.norm(k))))
        return result

    traces=[test(h,h,True) for h in trained]
    for j in (0,1):assert test(trained[j],trained[1-j])==traces[1-j]
    return dict(targets=vectors.tolist(),traces=traces)


def summarize(rows):
    results={}
    for port in ("contact","content"):
        correct=np.array([[[r[port]==goal for r,goal in zip(trace,order[1:])]
                           for trace,order in zip(row["traces"],ORDERS)] for row in rows])
        results[port]=dict(per_step=correct.sum(axis=(0,1)).tolist(),
                           both_first=int(correct[:,:,0].all(axis=1).sum()),
                           complete=int(correct.all(axis=2).sum()),
                           paired=int(correct.all(axis=(1,2)).sum()))
    results["quiet_after_end"]=sum(t[3]["activity"]<EPS for row in rows for t in row["traces"])
    return results


def run(folder,verify=False):
    parent=json.loads((PARENT/"genome.json").read_bytes())
    def check(file,value):
        if verify:
            if value!=json.loads((folder/file).read_bytes()):raise ValueError(file)
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/recall_chain.py",body="fixed T1 histories",
          context="Can one recollection trigger a sequence of different memories?",orders=[[0,1,2,3],[0,2,1,3]]))
    results={}
    histories=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        histories.extend(events[i:i+4] for i in range(len(events)-3))
    for port in recall_chain.PORTS:
        card=recall_chain.write(parent,port)
        board=recall_chain.grow(card)
        check(port+"-genome.json",card)
        rows=[trial(board,events) for events in histories]
        check(port+".json",rows)
        results[port]=summarize(rows)
        print(port,results[port],flush=True)
    check("results.json",results)
    return dict(replayed=verify,windows=len(histories))


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
