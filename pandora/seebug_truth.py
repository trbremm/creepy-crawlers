"""Can consequences overrule a confident, repeated local preference?"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from .retrofit import outcome_twins
from .seebug_difficulty import ROOT as PRIOR, dna, worker, practice, targets, challenge, walk

ROOT = PRIOR.parent/"seebug-truth"
CASES = {"weak":("weak",33801), "changed":("easy",33802),
         "noise":("easy",33802), "silent":("easy",33802)}


def initial(name,arm):
    state = json.loads((PRIOR/f"{CASES[name][0]}.json").read_bytes())
    if arm != "prior":
        state["gene"] = dna.inquiry(state["gene"]["seed"],arm)
    return state


def exam(state,changed,seed=33803,length=23):
    streams = challenge(seed,length)
    with worker(state) as c:
        replies = c(exam=[dict(stream=s,cues=list("KM")) for s in streams])
    return [[i for i,(s,r) in enumerate(zip(streams,replies,strict=True))
             if r[k]==targets(s,cue,not(changed and k==1))[0]] for k,cue in enumerate("KM")]


def experience(state,rows,case,offset=0):
    events,correct,feedback = [],[],[]
    with worker(state) as c:
        for i,(stream,cue) in enumerate(rows,offset):
            reply=c(practice=stream,cue=cue)
            hit=int(reply==targets(stream,cue,not(case=="changed" and cue=="M"))[0])
            bit=0 if case=="silent" or (case=="noise" and i%11==0) else hit
            info=c(bit=bit)
            correct.append(hit)
            feedback.append(bit)
            event=info.get("verdict")
            if event and (event["testing"] or event.get("misses")==3):
                events.append(dict(index=i,cue=cue,reply=reply,bit=bit,**{"decision":event}))
        return c(save=True),events,sum(correct),sum(feedback)


def trial(job):
    name,arm=job
    cfg,seed=CASES[name]
    rows=list(practice(seed,768))
    state=initial(name,arm)
    base=experience(state,list(practice(33800,96)),"stable")[0]
    changed=name=="changed"
    before=exam(base,changed)
    end,events,hits,bits=experience(base,rows,name)
    after=exam(end,changed)
    report=dict(before=before,after=after,fresh=exam(end,changed,33804,31),hits=hits,
                rewards=bits,questions=sum(e["decision"].get("misses")==3 for e in events),
                experiments=sum(e["decision"]["testing"] for e in events),
                writes=[e for e in events if e["decision"].get("write")],first=events[:5])
    if arm=="learn":
        seed=end["gene"]["seed"]
        report["walk"]=walk(end,seed,True)
        if changed:
            report["walk"][1::2]=walk(end,seed,False)[1::2]
        if name=="weak":
            cut=events[0]["index"]+1 if events else 384
            mid=experience(base,rows[:cut],name)[0]
            if experience(mid,rows[cut:],name,cut)[0]!=end:
                raise ValueError("cold replay changed")
            report["restart"]=cut
    return name,arm,report,end


def run():
    result={"comparison":{name:{} for name in CASES}}
    jobs=[(n,a) for n in CASES for a in ("prior","observe","learn")]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,arm,report,end in pool.map(trial,jobs):
            result["comparison"][name][arm]=report
            if arm=="learn":
                result[name]=end
    return result


def summary(results):
    return {n:{arm:[list(map(len,r["before"])),list(map(len,r["after"])),
                    list(map(len,r["fresh"])),r["questions"],len(r["writes"]),r["hits"]]
               for arm,r in arms.items()} for n,arms in results["comparison"].items()}


def grow(request,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    results=run()
    records=dict(results,request=dict(request=request,operation="pandora/seebug_truth.py",
                                      body="Seebug",source="80b8fa88"))
    for name,value in records.items():
        (out/f"{name}.json").write_text(json.dumps(value,indent=2,allow_nan=False)+"\n",encoding="utf8")
    return summary(results)


def verify(folder):
    results=run()
    for name,value in results.items():
        if json.loads((Path(folder)/f"{name}.json").read_bytes())!=value:
            raise ValueError(f"{name} diverged")
    return summary(results)


def responses(state, streams):
    with worker(state) as c:
        return c(exam=[dict(stream=s,cues=["M"]) for s in streams])


def encounter(state,case,begin,count,stream=None):
    log=[]
    if stream is None:
        stream=[0,4,4]
    with worker(state) as c:
        for i in range(begin,begin+count):
            reply=c(practice=stream,cue="M")
            new=case=="changed"
            real=int(reply==targets(stream,"M",not new)[0])
            bit=int(reply==targets(stream,"M",False)[0]) if case=="deceptive" else real
            if case=="zero" or (case=="burst" and i<3):
                bit=0
            info=c(bit=bit)
            log.append(dict(reply=reply,real=real,feedback=bit,confidence=info["confidence"],
                            decision=info.get("verdict")))
        return c(save=True),log


def witness():
    probe=[[0,4,4],[0,3,3]]
    data={}
    for arm in ("learn","observe","prior"):
        start=initial("changed",arm)
        warm,prefix=encounter(start,"stable",0,8)
        row=dict(warm=prefix,before=responses(warm,probe),cases={})
        for case in ("stable","changed","burst","zero","deceptive") if arm=="learn" else ("changed",):
            end,events=encounter(warm,case,0,9)
            if arm=="learn" and case=="changed":
                mid,first=encounter(warm,case,0,3)
                again,last=encounter(mid,case,3,6)
                if end!=again or events!=first+last:
                    raise ValueError("cold challenge diverged")
            row["cases"][case]=dict(events=events,after=responses(end,probe),
                                    same_k=warm["reader"]["keys"][0]==end["reader"]["keys"][0])
            if arm=="learn" and case in ("changed","deceptive"):
                if case=="changed":
                    honest=end
                elif honest!=end:
                    raise ValueError("indistinguishable channel differed")
        if arm=="learn" and not outcome_twins(row["cases"]["changed"]["events"],
                                              row["cases"]["deceptive"]["events"]):
            raise ValueError("channel leaked hidden grade")
        data[arm]=row
    return data


def record(name,result,folder=ROOT):
    path=Path(folder)/f"{name}.json"
    if path.exists():
        if json.loads(path.read_bytes())!=result:
            raise ValueError(f"{name} diverged")
    else:
        with path.open("x",encoding="utf8") as f:
            json.dump(result,f,indent=2,allow_nan=False)
            f.write("\n")


def mirror_cases():
    records=[]
    for start in range(4):
        for side in range(2):
            stream=[2*start,2*start+1-side,2*(start^(2>>side))+side]
            row=dict(stream=stream,old=targets(stream,"M",True)[0],new=targets(stream,"M",False)[0])
            warm,prefix=encounter(initial("changed","learn"),"stable",0,8,stream)
            row["prefix"]=prefix
            for case in ("changed","observe","burst","zero"):
                initial_state=warm
                if case=="observe":
                    initial_state=dict(warm,gene=dna.inquiry(29,"observe"))
                end,events=encounter(initial_state,"changed" if case=="observe" else case,0,9,stream)
                row[case]=dict(events=events,answer=responses(end,[stream])[0][0],
                               same_k=warm["reader"]["keys"][0]==end["reader"]["keys"][0])
            records.append(row)
    return records


def guarded_trial(job):
    name,arm,offset=job
    state=initial(name,arm)
    changed=name=="changed"
    pre=list(practice(33800+offset,96))
    rows=list(practice(CASES[name][1]+offset,768))
    base,early,_,_=experience(state,pre,"stable")
    end,events,hits,bits=experience(base,rows,name)
    all_events=early+events
    record=dict(before=exam(state,changed),after=exam(end,changed),fresh=exam(end,changed,33804,31),
                early=early,first=events[:6],hits=hits,rewards=bits,
                experiments=sum(e["decision"]["testing"] for e in all_events),
                writes=[e for e in all_events if e["decision"].get("write")])
    if arm in ("guard","search","renew"):
        seed=end["gene"]["seed"]
        record["walk"]=walk(end,seed,True)
        if changed:
            record["walk"][1::2]=walk(end,seed,False)[1::2]
        if changed and not offset:
            cut=next(e["index"]+1 for e in events if e["decision"].get("tries")==1)
            mid=experience(base,rows[:cut],name)[0]
            resumed=experience(mid,rows[cut:],name,cut)[0]
            if resumed!=end:
                raise ValueError("trial restart changed")
            record["restart"]=cut
    return name,arm,offset,record,end


def guarded_run(folder=ROOT):
    destination=Path(folder)/"guard"
    destination.mkdir(exist_ok=True)
    jobs=[(n,a,o) for o in (0,100) for n in CASES
          for a in (("guard","probe","prior") if o else ("guard","probe"))]
    result={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,arm,offset,r,end in pool.map(guarded_trial,jobs):
            key=name+("-new" if offset else "")
            result.setdefault(key,{})[arm]=r
            if arm=="guard":
                record(key,end,destination)
            print(key,arm,list(map(len,r["after"])),list(map(len,r["fresh"])),
                  len(r["writes"]),r["experiments"],r["hits"],flush=True)
    record("comparison",result,destination)


def example(start,side,depth):
    switch=2>>side
    prev=start if depth==2 else start^switch
    middle=1-side if depth==2 else side
    return [2*prev,2*prev+1-side,2*start+middle,2*(start^switch)+side]


def challenge_case(job):
    start,side,depth=job
    stream=example(start,side,depth)
    a=stream[0]//2
    probes=[stream,[2*(a^2),*stream],example(2*(start%2)+start//2,1-side,depth)]
    row=dict(stream=stream,old=targets(stream,"M",True)[0],new=targets(stream,"M",False)[0],
             expected=[targets(s,"M",False)[0] for s in probes])
    warm,prefix=encounter(initial("changed","search"),"stable",0,8,stream)
    row["prefix"]=prefix
    for case in ("changed","scout","burst","zero"):
        state=warm if case!="scout" else dict(warm,gene=dna.inquiry(29,"scout"))
        end,events=encounter(state,"changed" if case=="scout" else case,0,12,stream)
        if case=="changed" and start==0 and side==0:
            mid,_=encounter(state,case,0,5,stream)
            if encounter(mid,case,5,7,stream)[0]!=end:
                raise ValueError("candidate restart changed")
        row[case]=dict(events=events,answers=[r[0] for r in responses(end,probes)],
                       same_k=warm["reader"]["keys"][0]==end["reader"]["keys"][0])
    return row


def paths(folder=ROOT):
    jobs=[(a,b,c) for a in range(4) for b in range(2) for c in (2,3)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        cases=list(pool.map(challenge_case,jobs))
    record("paths",cases,folder)
    for k in ("changed","scout","burst","zero"):
        print(k,[sum(r[k]["answers"][i]==r["expected"][i] for r in cases) for i in range(3)],
              "writes",sum(bool((e["decision"] or {}).get("write")) for r in cases for e in r[k]["events"]))


def route_transfer(folder=ROOT):
    destination=Path(folder)/"transfer"
    destination.mkdir(exist_ok=True)
    jobs=[(n,a,0) for n in CASES for a in ("search","scout")]
    result={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name,arm,offset,r,end in pool.map(guarded_trial,jobs):
            result.setdefault(name,{})[arm]=r
            if arm=="search":
                record(name,end,destination)
            print(name,arm,list(map(len,r["after"])),list(map(len,r["fresh"])),
                  len(r["writes"]),r["experiments"],r["hits"],flush=True)
    record("comparison",result,destination)


def audit_case(row):
    stream=row["stream"]
    warm,_=encounter(initial("changed","search"),"stable",0,8,stream)
    cut=next(i+1 for i,e in enumerate(row["changed"]["events"]) if (e["decision"] or {}).get("write"))
    at,_=encounter(warm,"changed",0,cut,stream)
    end,_=encounter(at,"changed",cut,12-cut,stream)
    record=dict(stream=stream,write=cut)
    for label,state in (("before",warm),("commit",at),("later",end)):
        with worker(dict(state,randomState=warm["randomState"])) as c:
            replies=c(survey=[dict(stream=stream,cue="M") for _ in range(32)])
            answer=c(exam=[dict(stream=stream,cues=["M"])])[0][0]
        record[label]=dict(correct=sum(a["reply"]==row["new"] for a in replies),
                           deterministic=answer==row["new"],capped=state["law"]["active"][1])
    return record


def audit(folder=ROOT):
    cases=json.loads((ROOT/"paths.json").read_bytes())
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows=list(pool.map(audit_case,cases))
    record("sampled",rows,folder)
    for n in (6,9):
        group=[r for r in rows if r["write"]==n]
        print(n,len(group),[(k,sum(r[k]["correct"] for r in group),
                             sum(r[k]["deterministic"] for r in group),
                             sum(r[k]["capped"] for r in group))
                            for k in ("before","commit","later")])


def stability_case(job):
    row,mode=job
    stream=row["stream"]
    cut=next(i+1 for i,e in enumerate(row["changed"]["events"]) if (e["decision"] or {}).get("write"))
    state=initial("changed",mode)
    log=[]
    with worker(state) as c:
        for i in range(-8,36):
            answer=c(practice=stream,cue="M")
            hit=int(answer==(row["old"] if i<0 else row["new"]))
            info=c(bit=hit)
            if i>=0:
                log.append(dict(correct=hit,capped=info["active"],
                                write=bool((info.get("verdict") or {}).get("write"))))
            if i==-1:
                random_state=c(save=True)["randomState"]
            if i+1==cut:
                committed=c(save=True)
            if i==11:
                later=c(save=True)
        end=c(save=True)
    if mode=="renew" and row["stream"][:2]==[0,1]:
        if encounter(committed,"changed",cut,36-cut,stream)[0]!=end:
            raise ValueError("renewal restart changed")
    scores=[]
    for checkpoint in (later,end):
        with worker(dict(checkpoint,randomState=random_state)) as c:
            answers=c(survey=[dict(stream=stream,cue="M") for _ in range(32)])
            scores.append(sum(v["reply"]==row["new"] for v in answers))
    return dict(mode=mode,stream=stream,write=cut,log=log,scores=scores,
                retained=responses(end,[stream])[0][0]==row["new"])


def stability(folder=ROOT):
    cases=json.loads((ROOT/"paths.json").read_bytes())
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(stability_case,[(r,m) for r in cases for m in ("search","renew")]))
    record("stability",rows,folder)
    for mode in ("search","renew"):
        for n in (6,9):
            group=[r for r in rows if r["write"]==n and r["mode"]==mode]
            print(mode,n,[sum(r["scores"][j] for r in group) for j in (0,1)],
                  sum(r["retained"] for r in group),
                  sum(sum(z["capped"] for z in r["log"][n:]) for r in group))


def renewed(folder=ROOT):
    destination=Path(folder)/"renew"
    destination.mkdir(exist_ok=True)
    jobs=[(n,"renew",0) for n in CASES]
    result={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name,arm,offset,r,end in pool.map(guarded_trial,jobs):
            result[name]=r
            record(name,end,destination)
            print(name,list(map(len,r["after"])),list(map(len,r["fresh"])),
                  len(r["writes"]),sum(x["hit"] for x in r["walk"]),r["hits"],flush=True)
    record("comparison",result,destination)


if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--renew"]:
        renewed()
        sys.exit()
    if sys.argv[1:]==["--stability"]:
        stability()
        sys.exit()
    if sys.argv[1:]==["--sampled"]:
        audit()
        sys.exit()
    if sys.argv[1:]==["--transfer"]:
        route_transfer()
        sys.exit()
    if sys.argv[1:]==["--paths"]:
        paths()
        sys.exit()
    if sys.argv[1:]==["--guard"]:
        guarded_run()
        sys.exit()
    if sys.argv[1:]==["--mirror"]:
        cases=mirror_cases()
        record("mirror",cases)
        for r in cases:
            print(r["stream"],[e["reply"]==r["old"] for e in r["changed"]["events"][:3]],
                  [r[k]["answer"]==r["new"] for k in ("changed","observe","burst","zero")])
        sys.exit()
    data=witness()
    record("witness",data)
    for arm,row in data.items():
        for case,r in row["cases"].items():
            print(arm,case,row["before"],r["after"],[v["feedback"] for v in r["events"]])
