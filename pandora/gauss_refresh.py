"""A local volume learns when to replace a stored calibration strip."""
import argparse
import json
from pathlib import Path
import random
import tempfile

from .gauss_calibration import ROOT, LAYOUTS, SEEDS, cases, gauss, digest, offline, save, NAMES

PRICE = .06
COUNT = 4800


def bench(seed, exam=False):
    rng = random.Random(seed)
    trials = []
    for i, world in enumerate(cases(seed, 120 if exam else COUNT, exam)):
        old = LAYOUTS[i % 6] if exam else rng.choice(LAYOUTS)
        moves = [old] + [x for x in LAYOUTS if x != old]
        if not exam:
            moves = [old if rng.random() < .75 else rng.choice(moves[1:])]
        trials.extend((world, old, new) for new in moves)
    return trials


def run(seed, trials, **options):
    teacher = json.loads((ROOT/f"gauss/calibrated/pupil-{seed}.json").read_bytes())
    gene = gauss.refresh(seed)
    if teacher["gene"] != gene["reader"]:
        raise ValueError("Reader genome mismatch")
    worlds, previous, layouts = zip(*trials)
    return offline(gene, reader=teacher["state"], worlds=worlds, layouts=layouts,
                   previous=previous, price=PRICE, **options)


def assess(trials, rows, cached=False):
    groups = {k:dict(n=0, correct=0, buys=0, reads=0) for k in ("same","visible","hidden")}
    for (world, old, new), row in zip(trials, rows, strict=True):
        key = "same" if old == new else "visible" if old[0] != new[0] else "hidden"
        g = groups[key]
        g["n"] += 1
        g["correct"] += row["report"] == world["target"]
        g["buys"] += row["buy"]
        g["reads"] += len(row["path"]) + (0 if cached else 1+2*row["buy"])
    def net(change):
        return round(sum(weight*(g["correct"]-PRICE*g["reads"])/g["n"]
                         for weight,g in zip((1-change,.8*change,.2*change),groups.values())), 5)
    return dict(groups=groups, net25=net(.25), net90=net(.90), trace=digest(rows))


def grow(request, out):
    root = Path(out)
    root.mkdir(parents=True, exist_ok=False)
    save(root/"request.json", dict(request=request, operation="pandora/gauss_refresh.py",
                                   lessons=COUNT, price=PRICE, genome="gauss-v3"))
    exam = bench(91001, True)
    scores = {}
    for seed in SEEDS:
        school = bench(90000+seed)
        full = run(seed, school, teach=True)
        mid = COUNT//2
        half = run(seed, school[:mid], teach=True)["state"]
        tail = run(seed, school[mid:], teach=True, saved=half)
        if tail["rows"] != full["rows"][mid:] or tail["state"] != full["state"]:
            raise ValueError("Restart drift")
        frozen = full["state"]
        save(root/f"pupil-{seed}.json", dict(gene=gauss.refresh(seed), state=frozen,
                                              half=digest(half)))
        scores[seed] = {}
        for tag, opts in [("live",{}), ("cache",dict(force=0)), ("always",dict(force=1)),
                          ("split",dict(split=True)), ("newborn",{})]:
            result = run(seed, exam, saved=None if tag=="newborn" else frozen, **opts)
            if tag!="newborn" and result["state"]["weights"] != frozen["weights"]:
                raise ValueError("Exam update")
            scores[seed][tag] = assess(exam, result["rows"], tag=="cache")
            if tag=="live":
                save(root/f"choices-{seed}.json", [[r["buy"],r["report"]] for r in result["rows"]])
        save(root/"scores.json", scores)
    return {s:{k:v["net25"] for k,v in arms.items()} for s,arms in scores.items()}


def verify(folder):
    root = Path(folder)
    request = json.loads((root/"request.json").read_bytes())["request"]
    with tempfile.TemporaryDirectory() as tmp:
        replica = Path(tmp)/"replica"
        scores = grow(request, replica)
        for file in replica.glob("*.json"):
            if digest(json.loads(file.read_bytes())) != digest(json.loads((root/file.name).read_bytes())):
                raise ValueError(f"Mismatch in {file.name}")
    return scores


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--case", type=int, default=1, choices=range(120))
    p.add_argument("--layout", type=int, choices=range(6), default=5)
    p.add_argument("--seed", type=int, choices=SEEDS, default=11)
    a = p.parse_args()
    w, old, _ = bench(91001, True)[6*a.case]
    new = LAYOUTS[a.layout]
    pupil = json.loads((ROOT/f"gauss/refresh/pupil-{a.seed}.json").read_bytes())
    r = run(a.seed, [(w, old, new)], saved=pupil["state"])["rows"][0]
    print(json.dumps(dict(old=old, now=new, signal=r["field"], refresh=bool(r["buy"]),
                          path=r["path"], report=NAMES[r["report"]], reference=NAMES[w["target"]])))
