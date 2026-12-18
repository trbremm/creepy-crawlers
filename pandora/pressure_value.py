"""A matched test of credit for an optional second observation."""
import json
from pathlib import Path
import random
import tempfile

from .pressure_duet import N, PRICE, SEEDS, cases, digest, mendel, offline, save, summary, task


def shuffle_second(rows, seed):
    other = [w["second"] for w in rows]
    random.Random(seed).shuffle(other)
    return [dict(w,second=x) for w,x in zip(rows,other)]


def grow(request,out):
    root = Path(out)
    root.mkdir(parents=True,exist_ok=False)
    save(root/"request.json",dict(request=request,operation="pandora/pressure_value.py",
                                   lessons=N,price=PRICE,exam=364901,genome="pressure-v3"))
    exam = cases(364901,160)
    shuffled = shuffle_second(exam,364902)
    scores = {}
    for seed in SEEDS:
        gene = mendel.value(seed)
        school = cases(364000+seed,N,False,False)
        useless = shuffle_second(school,seed)
        full,poor,half = offline(gene,[task(x,True) for x in (school,useless,school[:N//2])])
        for name,r in (("pupil",full),("poor",poor),("half",half)):
            save(root/f"{name}-{seed}.json",dict(gene=gene,state=r["state"]))
        checkpoint = json.loads((root/f"half-{seed}.json").read_bytes())["state"]
        jobs = [task(school[N//2:],True,saved=checkpoint)]
        arms = dict(live={},always=dict(force=True),never=dict(force=False),
                    locked=dict(cut=dict(lock=True)),split=dict(cut=dict(split=True)),
                    early_only=dict(cut=dict(mute=10)),late_only=dict(cut=dict(mute=2)),
                    reset=dict(cut=dict(reset=True)),stale=dict(cut=dict(replay=True)),
                    poor={},surprise={},restored={})
        for name,opts in arms.items():
            state = poor if name in ("poor","restored") else full
            panel = shuffled if name in ("poor","surprise") else exam
            jobs.append(task(panel,saved=state["state"],**opts))
        tail,*results = offline(gene,jobs)
        if tail["rows"]!=full["rows"][N//2:] or tail["state"]!=full["state"]:
            raise ValueError("Restart drift")
        scores[seed] = {}
        for tag,r,job in zip(arms,results,jobs[1:],strict=True):
            if r["state"]["weights"]!=job["saved"]["weights"]:
                raise ValueError("Exam update")
            panel = shuffled if tag in ("poor","surprise") else exam
            scores[seed][tag] = summary(panel,r["rows"])
            if tag in ("live","poor"):
                save(root/f"{tag}-choices-{seed}.json",[[x["bought"],x["report"]] for x in r["rows"]])
        save(root/"scores.json",scores)
    return {s:[a["live"]["correct"],a["poor"]["ambiguous_buy"]] for s,a in scores.items()}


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
