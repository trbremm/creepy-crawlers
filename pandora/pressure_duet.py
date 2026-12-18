"""Two nonzero pulses, one pressure path, one optional paid resampling."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import tempfile

from .pressure_brain import ROOT, WORKER, FILES, SOURCES, mendel, digest, save, SEEDS, PRICE

N = 1280
BASE = ROOT/"gauss/pressure-duet"


def cases(seed, n, fresh=True, wide=True):
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        weak, strong = .22, 1.65
        levels = [strong if i & bit else weak for bit in (1, 2)]
        uncertain = bool(i & 4)
        def pair(values):
            return [dict(port=2*rng.randrange(4)+int(fresh), time=8*j,
                         amplitude=v*rng.choice([-1,1])*(1+rng.uniform(-1,1)*(.13 if wide else .05)))
                    for j,v in enumerate(values)]
        rows.append(dict(first=pair([levels[0],.64 if uncertain else levels[1]]),
                         second=pair(levels), ambiguous=uncertain,
                         target=int(levels[0]!=levels[1])))
    rng.shuffle(rows)
    return rows


def task(worlds, teach=False, **opts):
    keys = ("first","second","target") if teach else ("first","second")
    return dict(worlds=[{k:w[k] for k in keys} for w in worlds],teach=teach,price=PRICE,**opts)


def offline(gene,jobs):
    board = mendel.grow(gene)
    cmd = ["node","--permission",*["--allow-fs-read="+s for s in SOURCES],
           "--input-type=module","-e",WORKER.replace(FILES[0],SOURCES[0])]
    raw = json.dumps(dict(board=board,jobs=jobs),allow_nan=False).encode()
    reply = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))
    if reply["attempts"]:
        raise RuntimeError("Attempted network access")
    return reply["results"]


def summary(panel,rows):
    hits = sum(w["target"]==r["report"] for w,r in zip(panel,rows,strict=True))
    buys = [sum(r["bought"] for w,r in zip(panel,rows) if w["ambiguous"]==a)
            for a in (False,True)]
    return dict(correct=hits, clear_buy=buys[0], ambiguous_buy=buys[1],
                net=round((hits-PRICE*sum(buys))/len(rows),6),trace=digest(rows))


def grow(request,out):
    root = Path(out)
    root.mkdir(parents=True,exist_ok=False)
    save(root/"request.json",dict(request=request,operation="pandora/pressure_duet.py",
                                    school=N,price=PRICE,exam=364900))
    panels = {name:cases(364900,160,f,w) for name,f,w in (
        ("live",True,True),("port",True,False),("gain",False,True),("familiar",False,False))}
    exam = panels["live"]
    scores = {}
    for seed in SEEDS:
        gene = mendel.duet(seed)
        school = cases(364000+seed,N,False,False)
        other = [w["second"] for w in school]
        random.Random(seed).shuffle(other)
        useless = [dict(w,second=x) for w,x in zip(school,other)]
        flipped = [dict(w,target=1-w["target"]) for w in school]
        full,half,poor,reverse = offline(gene,[task(x,True) for x in
                                             (school,school[:N//2],useless,flipped)])
        save(root/f"half-{seed}.json",half["state"])
        checkpoint = json.loads((root/f"half-{seed}.json").read_bytes())
        state = full["state"]
        save(root/f"pupil-{seed}.json",dict(gene=gene,state=state))
        options = dict(live={},port={},gain={},familiar={},always=dict(force=True),
                       never=dict(force=False),reset=dict(cut=dict(reset=True)),
                       early_only=dict(cut=dict(mute=10)),late_only=dict(cut=dict(mute=2)),
                       locked=dict(cut=dict(lock=True)),split=dict(cut=dict(split=True)),
                       stale=dict(cut=dict(replay=True)),newborn=dict(saved=None),
                       useless=dict(saved=poor["state"]),reverse=dict(saved=reverse["state"]))
        jobs = [task(school[N//2:],True,saved=checkpoint)]
        for tag,opts in options.items():
            jobs.append(task(panels.get(tag,exam),**{"saved":state,**opts}))
        tail,*results = offline(gene,jobs)
        if tail["rows"]!=full["rows"][N//2:] or tail["state"]!=state:
            raise ValueError("Restart drift")
        scores[seed] = {}
        for tag,r,job in zip(options,results,jobs[1:],strict=True):
            if job["saved"] and r["state"]["weights"]!=job["saved"]["weights"]:
                raise ValueError("Frozen weights changed")
            scores[seed][tag] = summary(panels.get(tag,exam),r["rows"])
            if tag=="live":
                save(root/f"choices-{seed}.json",[[x["bought"],x["report"]] for x in r["rows"]])
        save(root/"scores.json",scores)
    return {s:a["live"]["correct"] for s,a in scores.items()}


def verify(folder):
    root = Path(folder)
    request = json.loads((root/"request.json").read_bytes())["request"]
    with tempfile.TemporaryDirectory() as tmp:
        replica = Path(tmp)/"replica"
        scores = grow(request,replica)
        for file in replica.glob("*.json"):
            if digest(json.loads(file.read_bytes()))!=digest(json.loads((root/file.name).read_bytes())):
                raise ValueError(f"Mismatch in {file.name}")
    return scores


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--case",type=int,choices=range(160),default=0)
    p.add_argument("--seed",type=int,choices=SEEDS,default=11)
    p.add_argument("--lock",action="store_true")
    p.add_argument("--stale",action="store_true")
    a = p.parse_args()
    w = cases(364900,160)[a.case]
    pupil = json.loads((BASE/f"pupil-{a.seed}.json").read_bytes())
    job = task([w],saved=pupil["state"],cut=dict(lock=a.lock,replay=a.stale))
    row = offline(pupil["gene"],[job])[0]["rows"][0]
    print(json.dumps(dict(trial=w,decision=row),indent=2))
