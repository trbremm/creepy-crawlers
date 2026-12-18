"""Chronos panel. The examiner alone knows event times and directions."""
import hashlib
import json
import random
import statistics
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mendel import chronos
from .chronos_worlds import worlds
from .chronos_score import score

ROOT=Path(__file__).resolve().parents[1]
GOAL="Detect unmarked contacts and separate echoes using reflex, predictive tissue and relative wave phases"
MODES=("ordinary","multiple","forecast","both","adaptive","sync","shifted","rotated","scramble",
       "reflex","misaligned","admit","replay","constant")
SEEDS=(11,29,47,101,103,107)


def worker(source=False, **opts):
    files=("pandora/chronos_source.mjs","volumes/voice.mjs") if source else (
        "pandora/chronos.mjs","volumes/chronos.mjs")
    return json.loads(subprocess.check_output(
        ["node","--permission",*["--allow-fs-read="+f for f in files],files[0]],
        cwd=ROOT,timeout=240,input=json.dumps(opts,allow_nan=False).encode()))


def practice(seed):
    rng=random.Random(seed)
    hits=[]
    tick=rng.randint(80,140)
    for k in rng.sample(range(8),8)*2:
        hits.append([tick,k,1])
        tick+=rng.randint(160,220)
    return dict(hits=hits,ticks=tick)


def calibration(truth,events):
    # Only the downstream examiner aligns practice events. No lag returns to tissue.
    lags=[t-a for a,k,_ in truth for t,j in events if k==j and 27<=t-a<=100]
    return int(statistics.median_low(lags)) if lags else 64


def shuffle(truth,result,lag,seed):
    # External comparator only. Match detector, receptor, amplitude stratum
    # and accepted count, then randomize which weak peaks reach memory.
    groups={}
    for t,k,x,phase,accepted in result["reflex"]["weak"]:
        groups.setdefault((k,int(10*x)),[]).append((t,k,accepted))
    rng=random.Random(seed)
    stats=[]
    for _ in range(32):
        events=list(result["both"]["events"])
        for group in groups.values():
            count=sum(a for _,_,a in group)
            events.extend([t,k] for t,k,_ in rng.sample(group,count))
        assert len(events)==len(result["reflex"]["events"])
        stats.append(score(truth,sorted(events),lag)["hits"])
    return dict(meanHits=statistics.mean(stats),minHits=min(stats),maxHits=max(stats),
                movable=sum(len(g) for g in groups.values() if 0<sum(a for _,_,a in g)<len(g)))


def panel(seed):
    board=chronos.grow(chronos.write())
    g=board["pupil"]
    cases=worlds(seed)
    cases["cut"]=dict(cases["regular"],cut=True)
    train=practice(seed)
    samples=worker(True,board=board,worlds=[train,*cases.values()])
    if any(any(x) for x in samples[-1]):
        raise ValueError("Seam bypass")
    practice_frames=samples[0]
    fit=worker(g=g,practice=practice_frames,streams=[practice_frames])
    model=fit["pupil"]
    lags={m:calibration(train["hits"],fit["panels"][0][m]["events"]) for m in MODES}
    streams=samples[1:]
    results=worker(g=g,model=model,streams=streams)["panels"]
    # Cold restart in the middle of the irregular stream. Offline gain
    # controls require the whole trace and are excluded from this test.
    i=list(cases).index("irregular")
    split=len(streams[i])//2
    first=worker(g=g,model=model,streams=[streams[i][:split]],checkpoint=True)["panels"][0]
    states={m:x["state"] for m,x in first.items()}
    second=worker(g=g,model=model,streams=[streams[i][split:]],resume=states)["panels"][0]
    for m in MODES[:-2]:
        joined=first[m]["events"]+[[t+split,k] for t,k in second[m]["events"]]
        if joined!=results[i][m]["events"] or second[m]["memory"]!=results[i][m]["memory"]:
            raise ValueError("Restart drift "+m)
    records={}
    for (name,case),result in zip(cases.items(),results):
        truth=[[t,k] for t,k,_ in case["hits"]]
        records[name]={}
        for mode,trial in result.items():
            trial.update(score(truth,trial["events"],lags[mode]))
            trial["updates"]=trial["contacts"]*case["ticks"]
            trace=trial["memory"]
            trial["last"]=([k for k,v in enumerate(trace) if v==max(trace) and v>0]==
                           sorted(k for t,k in truth if t==truth[-1][0]))
            records[name][mode]=trial
        result["reflex"]["shuffle"]=shuffle(truth,result,lags["reflex"],seed)
        if result["sync"]["events"]!=result["rotated"]["events"]:
            raise ValueError("Common rotation changed emissions")
    return dict(seed=seed,model=model,lags=lags,records=records,worlds=cases,restart=True)


def summarize(rows):
    return {m:{k:sum(item[m][k] for row in rows for name,item in row["records"].items()
                      if name!="cut") for k in ("expected","hits","misses","extras","orderErrors","exact")}
            for m in MODES}


def study(request,out,replay=False):
    if request!=GOAL:
        raise ValueError("Unknown Chronos school")
    out=Path(out)
    if not replay:
        out.mkdir(parents=True,exist_ok=False)

    def record(name,value):
        p=out/(name+".json")
        if replay:
            if json.loads(p.read_bytes())!=value:
                raise ValueError("Replay drift "+name)
        else:
            with p.open("x", encoding="utf8") as f:
                json.dump(value,f,allow_nan=False,separators=(",",":"))
                f.write("\n")

    files=["mendel/chronos.py","mendel/fusion.py","mendel/voice.py","volumes/voice.mjs",
           "volumes/chronos.mjs","pandora/chronos.mjs","pandora/chronos_source.mjs",
           "pandora/chronos.py","pandora/chronos_score.py","pandora/chronos_worlds.py"]
    record("request",dict(operation="pandora/chronos.py",request=request,
           hashes={p:hashlib.sha256((ROOT/p).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
                   for p in files}))
    record("genome",chronos.write())
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(panel,SEEDS))
    for row in rows:
        record(str(row["seed"]),row)
    scores=dict(development=summarize(rows[:3]),held=summarize(rows[3:]))
    record("scores",scores)
    return scores["held"]


def grow(request,out):
    return study(request,out)


def verify(folder):
    return study(GOAL,folder,True)
