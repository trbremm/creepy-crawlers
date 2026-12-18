"""Pandora comparison of a cue-local recovery mechanism on an existing bug."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from .bug_consequence import LAB, challenges, worker, practice, targets, dna, world, measure
from .bug_continuation import challenge


def old(seed):
    return json.loads((LAB/f"{seed}-reverse.json").read_bytes())


def train(state, rows, switch=None, drops=(), mask=None, offset=0):
    changes, gates, rewards = [], [], []
    with worker(state) as c:
        for i,(stream,cue) in enumerate(rows,offset):
            reply=c(practice=stream,cue=cue)
            reverse=switch is None or i<switch
            bit=int(reply==targets(stream,cue,reverse)[0]) if i not in drops else 0
            info=c(bit=bit,**({"probe":mask[i]} if mask is not None else {}))
            if info["active"]!=info["before"]:
                changes.append(dict(index=i,cue=cue,**info))
            gates.append(info["active"])
            rewards.append(bit)
        return c(save=True),changes,gates,rewards


def calibrate():
    state=dict(old(29),gene=dna.recovery(29,"calibrate"))
    after,_,_,_=train(state,list(practice(32501,512)))
    return after["gauge"]


def grade(state,streams,reverse=True):
    with worker(state) as c:
        answers=c(exam=[dict(stream=s,cues=list("KM")) for s in streams])
    return [sum(a[k]==targets(s,"KM",reverse)[k] for s,a in zip(streams,answers,strict=True))
            for k in (0,1)]


def rotate(rows,mask):
    other=list(mask)
    for cue in "KM":
        ids=[i for i,(_,c) in enumerate(rows) if c==cue]
        for j,i in enumerate(ids):
            other[i]=mask[ids[(j+len(ids)//2)%len(ids)]]
    return other


def experiment(gauge,seed,rows,mode,mask=None,switch=None,drops=(),restart=False):
    state=dict(old(seed),gene=dna.recovery(seed,mode),gauge=gauge)
    opts=dict(switch=switch,drops=drops,mask=mask)
    after,events,gates,rewards=train(state,rows,**opts)
    cold=None
    if restart:
        # Interrupt between the first contraction and its release, if any.
        cold=events[0]["index"]+1 if events else len(rows)//2
        half,*_=train(state,rows[:cold],**opts)
        resumed,*_=train(half,rows[cold:],offset=cold,**opts)
        if resumed!=after:
            raise ValueError("cold recovery diverged")
    check=grade(after,challenge(32502,21),reverse=switch is None)
    held=grade(after,challenges(seed),reverse=switch is None)
    data=dict(fresh=check,held=held,events=events,capped=sum(gates),rewards=sum(rewards),
              restart=cold,blocks=[sum(rewards[i:i+128]) for i in range(0,len(rows),128)])
    return data,after,gates


def walk(state,seed,reverse):
    scores=[]
    with worker(state) as c:
        for n in (8,12):
            scene=world(seed,n)
            base=c(arena=dict(scene,cue=None,arm="original"))["trace"]
            if c(arena=dict(scene,cue=None))["trace"]!=base:
                raise ValueError("unprompted gait changed")
            for cue in "KM":
                want=targets(scene["stream"],cue,reverse)[0]
                live=c(arena=dict(scene,cue=cue))["trace"]
                cut=c(arena=dict(scene,cue=cue,arm="memoryCut"))["trace"]
                if cut!=base:
                    raise ValueError("memory cut failed")
                scores.append(measure(live,base,scene,want))
    return scores


def fork(job):
    name,gauge,seed,rows,switch,arm,mask=job
    mode="yoked" if arm in ("schedule","rotate") else arm
    if arm=="schedule":
        mask=[i<2 for i in range(len(rows))]
    data,after,gates=experiment(gauge,seed,rows,mode,mask,switch,
                                restart=name=="weak" and arm=="adaptive")
    if arm=="adaptive":
        data["walk"]=walk(after,seed,switch is None)
    if name=="weak" and arm=="severed":
        if after["reader"]!=json.loads((LAB/"11-continued.json").read_bytes())["reader"]:
            raise ValueError("control does not reproduce prior school")
    if name=="weak" and arm=="schedule":
        if after["reader"]!=json.loads((LAB/"11-temporary.json").read_bytes())["reader"]:
            raise ValueError("reference timing changed")
    return name,arm,data,after,gates


def run():
    gauge=calibrate()
    config={"weak":(11,4911,None),"stable":(47,32503,None),
            "reversal":(47,32503,256),"later":(29,32504,512)}
    groups={n:(s,list(practice(r,2048)),switch) for n,(s,r,switch) in config.items()}
    exams=challenge(32502,21)
    report=dict(gauge=gauge,cases={},starts={})
    states={}
    for name,(s,rows,switch) in groups.items():
        report["starts"][name]=grade(old(s),exams,switch is None)
    def jobs():
        for name,(s,rows,switch) in groups.items():
            for arm in (("adaptive",) if name=="stable" else ("adaptive","severed","schedule")):
                yield name,gauge,s,rows,switch,arm,None
            if name=="weak":
                yield name,gauge,s,rows,switch,"latched",None
    with ThreadPoolExecutor(max_workers=3) as pool:
        more=[]
        for name,arm,data,state,gates in pool.map(fork,jobs()):
            report["cases"].setdefault(name,{})[arm]=data
            if arm=="adaptive":
                states[name]=state
                if any(gates):
                    seed,rows,switch=groups[name]
                    more.append((name,gauge,seed,rows,switch,"rotate",rotate(rows,gates)))
        for name,arm,data,_,_ in pool.map(fork,more):
            if data["capped"]!=report["cases"][name]["adaptive"]["capped"]:
                raise ValueError("unequal treatment count")
            report["cases"][name][arm]=data
    seed,rows,_=groups["stable"]
    report["slip"]=experiment(gauge,seed,rows[:128],"adaptive",drops=(0,))[0]
    return report,states


def summary(report):
    return {name:{arm:dict(fresh=sum(d["fresh"]),held=sum(d["held"]),
                            caps=d["capped"],reward=d["rewards"],
                            live=sum(t["hit"] for t in d["walk"]) if "walk" in d else None)
                  for arm,d in arms.items()} for name,arms in report["cases"].items()}


def grow(request,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    report,states=run()
    records={"request":dict(request=request,operation="pandora/seebug_recovery.py",
                           body="Seebug",source="81bfcb1f"),"comparison":report,**states}
    for key,value in records.items():
        (out/f"{key}.json").write_text(json.dumps(value,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return summary(report)


def verify(folder):
    folder=Path(folder)
    report,states=run()
    for key,value in {"comparison":report,**states}.items():
        if value!=json.loads((folder/f"{key}.json").read_bytes()):
            raise ValueError(f"{key} diverged")
    return summary(report)
