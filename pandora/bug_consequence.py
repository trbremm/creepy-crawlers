"""Pandora's one-bit school. Only the external examiner knows the convention."""
from contextlib import contextmanager
import json
from pathlib import Path
import random
import subprocess
import sys
from .meaning import PRIOR, targets
from .selective import ROOT, history, dna

SEEDS=(11,29,47)
FILES=["pandora/bug_consequence.mjs","volumes/selective.mjs","volumes/return_seams.mjs","volumes/voice.mjs"]


FILES+=["volumes/recalling_bug.mjs","pandora/bug_arena.mjs","walk/web/sim.js",
        "walk/web/vbug.js","walk/web/seebug.js","walk/web/vbug_parts.json","walk/web/seebug_parts.json"]


def birth(seed):
    old=json.loads((PRIOR/f"{seed}-AB.json").read_bytes())
    if old["tiles"] or "keys" in old["reader"]:
        raise ValueError("need a blank strip without learned cue weights")
    return dict(old,gene=dna.seebug(seed))


@contextmanager
def worker(state):
    board=dna.grow(state["gene"])
    cmd=["node","--permission",*["--allow-fs-read="+m for m in FILES],FILES[0]]
    with subprocess.Popen(cmd,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        def call(**kwargs):
            p.stdin.write(json.dumps(kwargs,allow_nan=False)+"\n")
            p.stdin.flush()
            return json.loads(p.stdout.readline())
        try:
            if call(board=board,state=dict(state,gene=board["gene"]))!="ready":
                raise RuntimeError("brain did not start")
            yield call
        finally:
            p.stdin.close()
            if p.wait(timeout=45):
                raise RuntimeError("offline worker failed")


def practice(seed,count):
    rng=random.Random(322000+seed)
    for _ in range(count):
        stream,_=history(rng,rng.randrange(3,7))
        yield stream,rng.choice("KM")


def learn(call,rows,reverse=False,yoked=None):
    rewards=[]
    for i,(stream,cue) in enumerate(rows):
        reply=call(practice=stream,cue=cue)
        bit=int(reply==targets(stream,[cue],reverse)[0]) if yoked is None else yoked[i]
        if call(bit=bit)!="ok":
            raise RuntimeError("feedback rejected")
        rewards.append(bit)
    return rewards


def grade(call,streams,reverse=False):
    trials=[dict(stream=s,cues=list("KM")) for s in streams]
    replies=call(exam=trials)
    wanted=[targets(s,"KM",reverse) for s in streams]
    return dict(total=len(trials)*2,correct=sum(x==y for a,b in zip(wanted,replies,strict=True)
                for x,y in zip(a,b,strict=True)),both=sum(a==b for a,b in zip(wanted,replies,strict=True)))


def challenges(seed):
    rng=random.Random(seed+90123)
    rows=[]
    for n in (7,9,13,17):
        for _ in range(12):
            while True:
                stream,_=history(rng,n)
                left,right=targets(stream,"KM",False)
                if None not in left+right and left[2]!=right[2]:
                    rows.append(stream)
                    break
    return rows


def train(seed,arm,rows,bits=None):
    state=birth(seed)
    state["gene"]=dna.seebug(seed,mirror=arm!="untied")
    reverse=arm=="reverse"
    with worker(state) as c:
        first=learn(c,rows[:1024],reverse,bits)
        half=c(save=True)
        last=learn(c,rows[1024:],reverse,None if bits is None else bits[1024:])
        final=c(save=True)
        score=grade(c,challenges(seed),reverse)
    with worker(half) as c:
        resumed=learn(c,rows[1024:],reverse,None if bits is None else bits[1024:])
        if resumed!=last or final!=c(save=True):
            raise RuntimeError("training restart drift")
    return final,first+last,score


def school(folder):
    folder.mkdir(parents=True,exist_ok=True)
    report={}
    for seed in SEEDS:
        rows=list(practice(seed,2048))
        shuffled=None
        for arm in ("ordinary","reverse","shuffled","untied"):
            state,bits,score=train(seed,arm,rows,shuffled if arm=="shuffled" else None)
            if arm=="ordinary":
                shuffled=bits.copy()
                random.Random(seed+122).shuffle(shuffled)
            name=f"{seed}-{arm}"
            report[name]=dict(restart=True,blocks=[sum(bits[i:i+256]) for i in range(0,len(bits),256)],exam=score)
            print(name,score,flush=True,file=sys.stderr)
            with (folder/f"{name}.json").open("x") as f:
                json.dump(state,f,indent=2)
    with (folder/"school.json").open("x") as f:
        json.dump(report,f,indent=2)
    return report

LAB=ROOT/"ouroboros/bug-consequence"


def world(seed,n):
    rng=random.Random(seed*322+n)
    while True:
        stream,_=history(rng,n)
        a,b=targets(stream,"KM",False)
        if None not in a+b and a[2]!=b[2]:
            break
    x,y=rng.uniform(2.85,3.15),rng.uniform(1.1,1.3)
    return dict(stream=stream,food=[[x,y],[x,-y]],start=[rng.uniform(-.08,.08) for _ in range(8)],
                ticks=len(stream)+100)


def first(rows,other,key):
    return next((i for i,(a,b) in enumerate(zip(rows,other,strict=True)) if a[key]!=b[key]),None)


def measure(trace,base,scene,want):
    from math import dist
    import hashlib
    onset=len(scene["stream"])
    arrival=next(((i,j) for i,t in enumerate(trace) for j,f in enumerate(scene["food"])
                  if dist(t["head"],f)<.65), (None,None))
    return dict(arrival=arrival[0],source=arrival[1],hit=arrival[1]==want[2],
                recall=trace[onset]["reply"],correct=trace[onset]["reply"]==want,
                changed={k:first(trace,base,k) for k in ("join","cord","requested","head","eye")},
                final=trace[-1]["head"],
                digest=hashlib.sha256(json.dumps(trace,sort_keys=True,allow_nan=False).encode()).hexdigest())


def check_restart(state,call,scene,whole):
    tick=len(scene["stream"])+20
    head=call(arena=dict(scene,ticks=tick,checkpoint=True))
    with worker(state) as new:
        tail=new(arena=dict(scene,resume=head["state"],stream=[],ticks=scene["ticks"]-tick))
    if head["trace"]+tail["trace"]!=whole:
        raise ValueError("closed-loop continuation changed")
    return tick


def arena(folder=LAB,seeds=SEEDS):
    rows=[]
    for seed in seeds:
        for lesson in ("ordinary","reverse","shuffled"):
            state=json.loads((folder/f"{seed}-{lesson}.json").read_bytes())
            with worker(state) as call:
                for n in (8,12):
                    scene=world(seed,n)
                    base=call(arena=dict(scene,cue=None,arm="original"))["trace"]
                    if call(arena=dict(scene,cue=None))["trace"]!=base:
                        raise ValueError("unprompted gait changed")
                    for cue in "KM":
                        want=targets(scene["stream"],cue,lesson=="reverse")[0]
                        query=dict(scene,cue=cue)
                        arms={"original":measure(base,base,scene,want)}
                        controls=("live",) if lesson=="shuffled" else (
                            "live","memoryCut","outputCut","motorCut","cross")
                        for arm in controls:
                            trace=call(arena=dict(query,arm=arm))["trace"]
                            if arm in ("memoryCut","outputCut") and trace!=base:
                                raise ValueError("cut did not restore baseline")
                            arms[arm]=measure(trace,base,scene,want)
                            if arm=="live" and n==8 and cue=="K":
                                arms[arm]["restart"]=check_restart(state,call,query,trace)
                            if arm=="live" and seed==11 and n==8:
                                arms[arm]["samples"]=[dict(tick=t,**trace[t]) for t in
                                    (len(scene["stream"]),len(scene["stream"])+18,len(trace)-1)]
                        rows.append(dict(seed=seed,n=n,lesson=lesson,cue=cue,want=want,arms=arms))
    return rows


def summary(rows):
    live=[r for r in rows if r["lesson"]!="shuffled"]
    shuffled=[r for r in rows if r["lesson"]=="shuffled"]
    totals={arm:sum(r["arms"][arm]["hit"] for r in live) for arm in live[0]["arms"]}
    return dict(trials=len(live),hits=totals,shuffled=sum(r["arms"]["live"]["hit"] for r in shuffled),
                shuffled_trials=len(shuffled),restarts=sum("restart" in r["arms"]["live"] for r in rows),
                changed_senses=sum(r["arms"]["live"]["changed"]["eye"] is not None for r in live))


def grow(request,out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    (out/"request.json").write_text(json.dumps(dict(operation="pandora/bug_consequence.py",
        request=request,body="Seebug",source="ouroboros/bug-consequence"),indent=2)+"\n",encoding="utf-8")
    rows=arena()
    (out/"traces.json").write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n")
    return summary(rows)


def verify(folder):
    folder=Path(folder)
    rows=arena()
    if rows!=json.loads((folder/"traces.json").read_bytes()):
        raise ValueError("arena replay differs")
    return summary(rows)


if __name__=="__main__":
    school(Path(sys.argv[1]))
