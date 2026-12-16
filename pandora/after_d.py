"""Long autonomous continuations from the previously scored joint chain."""
from collections import Counter
import gzip,json
from pathlib import Path
import numpy as np
from .recall_chain import ROOT,SOURCE,SEEDS,ORDERS,EPS,save,recall_chain,Chain,identify

GOAL="Do it. Let him keep remembering and see where he goes after D."
PARENT=ROOT/"frankenbolt-chain"
N=1024
TOL=1e-7


def period(x):
    for k in range(1,65):
        if np.max(np.linalg.norm(x[-128:]-x[-128-k:-k],axis=1))<=TOL:return k
    return 0


def case(board,events,j,reference):
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    source=Chain(board)
    for e in events:source.experience(e)
    for i in ORDERS[j]:source.rehearse(cues[i])
    bank=np.array([source.source.read(c) for c in cues])
    np.testing.assert_array_equal(bank,reference["targets"])
    def fresh():
        h=Chain(board)
        h.transplant(source)
        h.links[:]=source.links
        return h
    h=fresh()
    h.start(cues[0])
    a=h.trace.copy()
    strengths=[]
    target=reference["traces"][j]
    for i in range(3):
        _,v=h.advance()
        np.testing.assert_array_equal(v,target[i]["vector"])
        strengths.append(h.raw_strength)
    success=all(r["content"]==goal for r,goal in zip(target,ORDERS[j][1:]))
    exact=fresh()
    exact.start(cues[3])
    noisy=fresh()
    noisy.trace=h.trace+1e-8*a
    states=[]
    values=[]
    distances=[]
    for i in range(N):
        if i==N//2:
            old=h
            h=fresh()
            h.trace=np.array(json.loads(json.dumps(old.trace.tolist())))
        k,v=h.advance()
        if i<2:np.testing.assert_array_equal(v,target[i+3]["vector"])
        if N//2<=i<N//2+8:
            np.testing.assert_array_equal(old.advance()[1],v)
            np.testing.assert_array_equal(old.trace,h.trace)
        states.append(h.trace)
        values.append(v)
        strengths.append(h.raw_strength)
        if i<128:
            _,other=exact.advance()
            noisy.advance()
            if i==0:direct=identify(other,bank)
            distances.append([np.linalg.norm(h.trace-arm.trace) for arm in (exact,noisy)])
    states=np.array(states)
    values=np.array(values)
    ids=np.array([identify(v,bank) for v in values])
    labels=''.join('ABCD?'[x] for x in ids)
    late=states[-128:]
    assert np.isfinite(states).all()
    return dict(order=j,correct=success,labels=labels,period=period(states),
                label_period=period(ids[:,None]),direct='ABCD?'[direct],
                quiet=bool(np.max(np.linalg.norm(late,axis=1))<=EPS),
                gain=strengths[3]/float(np.median(strengths[:3])),
                min_raw=min(strengths[3:]),peak_exact=float(max(d[0] for d in distances)),
                peak_noise=float(max(d[1] for d in distances)),
                last_exact=float(distances[-1][0]),last_noise=float(distances[-1][1]),
                vectors=values.tolist(),raw=strengths,distances=np.array(distances).tolist())


def summary(rows):
    return dict(n=len(rows),cycles=dict(sorted(Counter(str(r["period"]) for r in rows).items())),
        label_cycles=dict(sorted(Counter(str(r["label_period"]) for r in rows).items())),
        quiet=sum(r["quiet"] for r in rows),same_D=sum(r["labels"][0]==r["direct"] for r in rows),
        noise_diverged=sum(r["peak_noise"]>.1 for r in rows),
        raw_ratio=float(np.median([r["gain"] for r in rows])),
        lowest_raw=min(r["min_raw"] for r in rows))


def run(p,verify=False):
    card=json.loads((PARENT/"joint-genome.json").read_bytes())
    board=recall_chain.grow(card)
    refs=json.loads((PARENT/"joint.json").read_bytes())
    def check(file,value):
        if verify:
            if value!=json.loads((p/file).read_bytes()):raise ValueError(file)
        else:save(p/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/after_d.py",steps=N,body="fixed T1 histories"))
    check("genome.json",card)
    rows=[]
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        for i in range(len(events)-3):
            ref=refs[len(rows)//2]
            for j in (0,1):
                r=case(board,events[i:i+4],j,ref)
                path=p/f"{seed}-{i}-{j}.json.gz"
                if verify:
                    with gzip.open(path) as f:assert json.load(f)==r
                else:
                    with gzip.open(path,"xt",compresslevel=2) as f:json.dump(r,f,allow_nan=False)
                rows.append(dict(seed=seed,window=i,**{k:v for k,v in r.items() if k not in ("vectors","raw","distances")}))
        print(seed,len(rows),flush=True)
    check("tails.json",rows)
    good=[r for r in rows if r["correct"]]
    pairs=[(a,b) for a,b in zip(rows[::2],rows[1::2]) if a["correct"] and b["correct"]]
    assert len(rows)==96 and len(good)==66 and len(pairs)==27
    results=dict(all=summary(rows),correct=summary(good),paired=len(pairs),
        different_exact=sum(a["direct"]!=b["direct"] for a,b in pairs))
    check("results.json",results)
    return dict(replayed=verify,results=results)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
