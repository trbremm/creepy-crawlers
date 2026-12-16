"""Let the joint retrieval circuit write its own continuation, then restart it."""
import gzip,json
from pathlib import Path
import numpy as np
from mendel import self_rehearsal
from .recall_chain import ROOT,SOURCE,SEEDS,ORDERS,Chain,identify,save

GOAL="Try your next experiment"
PARENT=ROOT/"frankenbolt-after-d"
ARMS=("frozen","one","eight","scrambled")
N=8


def mean_error(a,b):
    return float(np.mean(np.linalg.norm(np.asarray(a)-b,axis=1)))


def trial(board,seed,window,j,events):
    with gzip.open(PARENT/f"{seed}-{window}-{j}.json.gz") as f:previous=json.load(f)
    base=Chain(board)
    for event in events:base.experience(event)
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    order=ORDERS[j]
    for i in order:base.rehearse(cues[i])
    bank=np.array([base.source.read(c) for c in cues])
    def fresh(src):
        h=Chain(board)
        h.transplant(src)
        h.links[:]=src.links
        assert not h.trace.any() and not h.source.tissue.active.any()
        return h

    def labels(vectors):
        return "".join("ABCD?"[identify(v,bank)] for v in vectors)

    h=fresh(base)
    h.start(cues[0])
    start=h.trace.copy()
    prefix=labels([h.advance()[1] for _ in range(3)])
    d=h.trace.copy()
    assert previous["correct"]==(prefix=="".join("ABCD"[i] for i in order[1:]))

    def imagine(count):
        branch=fresh(base)
        branch.trace=d.copy()
        inputs,keys,vectors=[],[],[]
        for t in range(N):
            inputs.append(branch.trace.copy())
            k,v=branch.advance(learn=t<count)
            keys.append(k)
            vectors.append(v)
        return branch,np.array(inputs),np.array(keys),np.array(vectors)

    frozen,original_inputs,original,reference=imagine(0)
    np.testing.assert_array_equal(reference,previous["vectors"][:N])
    eight,inputs,keys,vectors=imagine(N)
    # Exact transition replay checks that only the learned contacts changed.
    ordered=fresh(base)
    scrambled=fresh(base)
    for t in range(N):
        ordered.associate(inputs[t],keys[t])
        scrambled.associate(inputs[t],keys[(t+1)%N])
    np.testing.assert_array_equal(ordered.links,eight.links)
    arms=dict(frozen=(frozen,original_inputs,original,reference),one=imagine(1),
              eight=(eight,inputs,keys,vectors),scrambled=(scrambled,inputs,keys,vectors))
    result={}
    for name,(trained,traces,target,content) in arms.items():
        probe=fresh(trained)
        probe.start(cues[0])
        recalled=labels([probe.advance()[1] for _ in range(3)])
        branch=[]
        outputs=[]
        for t in range(64):
            key,vector=probe.advance()
            if t==0:first_strength=probe.raw_strength
            branch.append(key)
            outputs.append(vector)
        if name=="frozen":
            np.testing.assert_array_equal(outputs,previous["vectors"][:64])
            assert recalled==prefix
        noisy=fresh(trained)
        noisy.trace=d+.1*start
        disturbed=[noisy.advance()[0] for _ in range(N)]
        def direct(links):
            return mean_error([np.einsum("ij,j->i",links,x) for x in traces],target)
        text=labels(outputs)
        generated=labels(content)
        result[name]=dict(prefix=recalled,generated=generated,after=text,
            retained=recalled==prefix,matched=sum(a==b and a!="?" for a,b in zip(text,generated)),
            strength=first_strength,local_before=direct(base.links),local_after=direct(trained.links),
            restart_own=mean_error(branch[:N],target),restart_original=mean_error(branch[:N],original),
            disturbed_own=mean_error(disturbed,target),disturbed_original=mean_error(disturbed,original),
            fixed=bool(np.max(np.linalg.norm(np.diff(branch[-16:],axis=0),axis=1))<1e-7))
    return dict(seed=seed,window=window,order=j,correct=previous["correct"],arms=result)


def summary(rows):
    results={}
    for arm in ARMS:
        a=[r["arms"][arm] for r in rows]
        fields=["strength","local_before","local_after","restart_own","restart_original",
                "disturbed_own","disturbed_original"]
        results[arm]=dict(n=len(a),retained=sum(t["retained"] for t in a),
            matched=sum(t["matched"] for t in a),fixed=sum(t["fixed"] for t in a),
            complete=sum(t["matched"]==N for t in a),
            improved=sum(t["disturbed_original"]<r["arms"]["frozen"]["disturbed_original"] for t,r in zip(a,rows)),
            medians={k:float(np.median([t[k] for t in a])) for k in fields})
    return results


def run(folder,verify=False):
    card=self_rehearsal.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=self_rehearsal.grow(card)
    def check(file,value):
        if verify:
            if value!=json.loads((folder/file).read_bytes()):raise ValueError(file)
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/self_rehearsal.py",
          context="Let the internal continuations after D deform memory, then start again at A.",
          body="isolated T1 recall",writes=[0,1,N]))
    check("genome.json",card)
    check("board.json",board)
    rows=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        trials=[trial(board,seed,i,j,events[i:i+4]) for i in range(len(events)-3) for j in (0,1)]
        check(f"{seed}.json",trials)
        rows.extend(trials)
        print(seed,len(rows),flush=True)
    good=[r for r in rows if r["correct"]]
    assert len(rows)==96 and len(good)==66
    results=dict(all=summary(rows),correct=summary(good))
    check("results.json",results)
    return dict(replayed=verify,cases=len(rows))


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
