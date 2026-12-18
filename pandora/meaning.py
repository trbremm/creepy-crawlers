"""Event associations. The examiner alone sees the meaning of each token."""
import json
import random
from .seam_cases import cases
from .selective import LAB as PRIOR, SEEDS, dna, history, worker

LAB=PRIOR.parent/"meaning"
CUES="KMPR"
SILENCE=[None]*3


def tags(before, after):
    change=int(before[:2]!=after[:2])
    agree=int(before[0]==before[1])
    return [change,1-change,agree,1-agree]


def event(row):
    return [2*row["start"],row["observations"][-1]]


def pair(obs):
    return [obs>>2,(obs>>1)&1]


def fit(seed, reverse=False, basis="full"):
    saved=json.loads((PRIOR/f"{seed}-AB.json").read_bytes())
    saved["gene"]=dna.associative(seed,basis)
    practice=[]
    for r in cases(1):
        if r["start"]==3:
            continue
        stream=event(r)
        bits=tags(r["answers"][0],pair(stream[-1]))
        practice.append(dict(stream=stream,feedback=[v^int(reverse) for v in bits]))
    return worker(saved["gene"],saved=saved,ground=practice)


def targets(stream,cues,reverse):
    out=[]
    for c in cues:
        idx=CUES.index(c)^int(reverse)
        for i in range(len(stream)-1,0,-1):
            before=pair(stream[i-1])
            if tags(before,pair(stream[i]))[idx]:
                out.append(before+[stream[i]&1])
                break
        else:
            out.append(SILENCE)
    return out


def singles(state,reverse=False):
    trials=[dict(stream=event(r),cues=list(CUES),append=[]) for r in cases(1)]
    replies=worker(state["gene"],saved=state,queries=trials)
    scores=[0,0]
    for i,(t,r) in enumerate(zip(trials,replies,strict=True)):
        expected=targets(t["stream"],CUES,reverse)
        scores[int(i>=12)]+=sum(a==b for a,b in zip(expected,r["answers"],strict=True))
    return scores


def schedule(seed):
    rng=random.Random(32000+seed)
    jobs=[]
    def add(kind,stream,append,alphabet=CUES):
        cues=list(alphabet)
        rng.shuffle(cues)
        jobs.append((kind,dict(stream=stream,cues=cues,append=append)))
    for n in (7,13,31):
        for _ in range(10):
            stream,_=history(rng,n+1)
            add("random",stream[:-1],stream[-1:])
    for base in (0,2):
        alphabet=CUES[base:base+2]
        for n in (4,8,16):
            seen=set()
            for _ in range(5000):
                stream,_=history(rng,n+1)
                before=stream[:-1]
                freq=sum(tags(pair(x),pair(y))[base] for x,y in zip(before,before[1:]))
                if freq!=n//2 or tuple(stream) in seen:
                    continue
                a=targets(before,alphabet,False)
                b=targets(stream,alphabet,False)
                if a[0]==a[1] or sum(x!=y for x,y in zip(a,b))!=1:
                    continue
                seen.add(tuple(stream))
                add("balanced",before,stream[-1:],alphabet)
                if len(seen)==8:
                    break
            assert len(seen)==8
    for gap in (1,5,21,63):
        # Both first writes end on 11. The later no-op suffix is identical.
        for start,end in ((2,6),(4,7)):
            add("suffix",[start,end]+[6]*gap,[7],"KM")
    for start in range(4):
        add("absent",[2*start]+[2*start+i%2 for i in range(12)],[2*start])
    return jobs


def assess(state,reverse,jobs):
    replies=worker(state["gene"],saved=state,queries=[t for _,t in jobs])
    result={}
    for (kind,q),r in zip(jobs,replies,strict=True):
        scores=result.setdefault(kind,dict(trials=0,queries=0,hits=0,missing=0,silent=0,
                    latest_only=0,oldest=0,cut_hits=0,opposite=0,after=0,restart=0,joint=0,intact=0))
        cues=q["cues"]
        want=targets(q["stream"],cues,reverse)
        post=targets(q["stream"]+q["append"],cues,reverse)
        other=targets(q["stream"],cues,not reverse)
        scores["trials"]+=1
        scores["queries"]+=len(cues)
        scores["intact"]+=r["intact"]
        scores["joint"]+=r["intact"] and r["answers"]==want and r["shifted"]==r["resumed"]==post
        for i,y in enumerate(want):
            scores["hits"]+=r["answers"][i]==y
            scores["missing"]+=y==SILENCE
            scores["silent"]+=y==SILENCE and r["answers"][i]==SILENCE
            scores["latest_only"]+=r["newest"][i]==y
            scores["oldest"]+=r["oldest"][i]==y
            scores["cut_hits"]+=y!=SILENCE and r["cut"][i]==y
            scores["opposite"]+=r["answers"][i]==other[i]
            scores["after"]+=r["shifted"][i]==post[i]
            scores["restart"]+=r["resumed"][i]==post[i]
    return result


def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    records={}
    for seed in SEEDS:
        jobs=schedule(seed)
        for reverse in (False,True):
            arm=f"{seed}-"+("reverse" if reverse else "ordinary")
            scores={}
            for basis in ("linear","full","even"):
                state=fit(seed,reverse,basis)
                scores[basis]=singles(state,reverse)
            report=assess(state,reverse,jobs)
            records[arm]=dict(singles=scores,report=report)
            print(arm,scores,[r["joint"] for r in report.values()],flush=True)
            with (folder/f"{arm}.json").open("x") as f:
                json.dump(state,f,indent=2)
    with (folder/"scores.json").open("x") as f:
        json.dump(records,f,indent=2)


if __name__=="__main__":
    import sys
    from pathlib import Path
    run(Path(sys.argv[1]))
