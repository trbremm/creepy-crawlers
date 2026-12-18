"""Pandora grows and evaluates an insulated pulse timing brain offline."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import tempfile

from mendel import pressure_brain as mendel
from .cajal_school import ROOT, WORKER, FILES, SEEDS, digest

SOURCES = ["pandora/pressure_brain.mjs", "volumes/power_cells.mjs", "volumes/pressure_brain.mjs",
           "volumes/cajal_stop.mjs", "volumes/voice.mjs"]
PRICE = .16
LESSONS = 1600


def cases(seed, count, exam=False):
    rng = random.Random(seed)
    trials = []
    for i in range(count):
        times = [8*(i%2), 8*((i//2)%2)]
        blank = (i//4)%2 == 1
        def pulse(t):
            low, high = (.84, 1.16) if exam else (.95, 1.05)
            return dict(time=t, amplitude=rng.choice([-1,1])*rng.uniform(low,high),
                        port=rng.choice([1,3,5,7] if exam else [0,2,4,6]))
        second = [pulse(t) for t in times]
        first = [pulse(t) for t in times]
        if blank:
            for x in first:
                x["amplitude"] = 0
        trials.append(dict(first=first, second=second, blank=blank,
                           target=int(times[0]!=times[1])))
    rng.shuffle(trials)
    return trials


def offline(seed, worlds, saved=None, teach=False, **options):
    board = mendel.grow(mendel.write(seed))
    data = [dict(first=w["first"],second=w["second"]) for w in worlds]
    if teach:
        for x,w in zip(data, worlds, strict=True):
            x["target"] = w["target"]
    job = dict(worlds=data, saved=saved, price=PRICE, teach=teach, **options)
    script = WORKER.replace(FILES[0], SOURCES[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+s for s in SOURCES],
           "--input-type=module", "-e", script]
    raw = json.dumps(dict(board=board,jobs=[job]), allow_nan=False).encode()
    reply = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))
    if reply["attempts"]:
        raise RuntimeError("Attempted network access")
    return reply["results"][0]


def score(worlds,rows):
    hits = sum(r["report"]==w["target"] for r,w in zip(rows,worlds,strict=True))
    buys = [sum(r["bought"] for r,w in zip(rows,worlds) if w["blank"]==b)
            for b in (False,True)]
    return dict(correct=hits, clear_buy=buys[0], blank_buy=buys[1],
                net=(hits-PRICE*sum(buys))/len(rows), trace=digest(rows))


def save(path,data):
    path.write_text(json.dumps(data,sort_keys=True,allow_nan=False)+"\n",encoding="utf8")


def grow(request,out):
    root = Path(out)
    root.mkdir(parents=True,exist_ok=False)
    save(root/"request.json",dict(request=request,operation="pandora/pressure_brain.py",
         genome="pressure-v1",lessons=LESSONS,price=PRICE,exam=360004))
    exam = cases(360004,160,True)
    scores = {}
    for seed in SEEDS:
        school = cases(seed+360000,LESSONS)
        full = offline(seed,school,teach=True)
        mid = LESSONS//2
        half = offline(seed,school[:mid],teach=True)["state"]
        save(root/f"half-{seed}.json",half)
        tail = offline(seed,school[mid:],json.loads((root/f"half-{seed}.json").read_bytes()),True)
        if tail["rows"]!=full["rows"][mid:] or tail["state"]!=full["state"]:
            raise ValueError("Restart drift")
        frozen = full["state"]
        save(root/f"pupil-{seed}.json",dict(gene=mendel.write(seed),state=frozen))
        reverse = offline(seed,[dict(w,target=1-w["target"]) for w in school],teach=True)["state"]
        scores[seed] = {}
        for tag,opts in [("live",{}),("locked",dict(cut=dict(lock=True))),
                         ("split",dict(cut=dict(split=True))),("always",dict(force=True)),
                         ("never",dict(force=False)),("stale",dict(cut=dict(replay=True))),
                         ("newborn",{}),("reverse",{}),("polarity",{})]:
            state = None if tag=="newborn" else reverse if tag=="reverse" else frozen
            panel = exam
            if tag=="polarity":
                panel = [{**w, **{k:[dict(x,amplitude=-x["amplitude"]) for x in w[k]]
                                   for k in ("first","second")}} for w in exam]
            result = offline(seed,panel,state,**opts)
            if state and result["state"]["weights"]!=state["weights"]:
                raise ValueError("Frozen weights changed")
            rows = result["rows"]
            scores[seed][tag] = score(exam,rows)
            if tag=="live":
                save(root/f"choices-{seed}.json",[[r["bought"],r["report"]] for r in rows])
        save(root/"scores.json",scores)
    return {s:{k:v["correct"] for k,v in arms.items()} for s,arms in scores.items()}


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
    w = cases(360004,160,True)[a.case]
    pupil = json.loads((ROOT/f"gauss/pressure-brain/pupil-{a.seed}.json").read_bytes())
    mendel.grow(pupil["gene"])
    row = offline(a.seed,[w],pupil["state"],cut=dict(lock=a.lock,replay=a.stale))["rows"][0]
    print(json.dumps(dict(trial=w,decision=row),indent=2))
