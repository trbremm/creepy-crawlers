"""Cross the same unknown specimens with all socket arrangements."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import random
import tempfile

from mendel import gauss
from .gauss import ROOT, SEEDS, cases, digest, offline, reference, save, NAMES

LAYOUTS = list(permutations(range(3)))
BASE = ROOT/"gauss"/"paired"
COUNT = 4000


def cross(worlds):
    return [w for w in worlds for _ in LAYOUTS], LAYOUTS*len(worlds)


def practice(seed, gene):
    worlds, layouts = cross(cases(71000+seed, COUNT))
    order = list(range(len(worlds)))
    random.Random(seed).shuffle(order)

    def train(indices, saved=None):
        return offline(gene, teach=True, saved=saved,
                       worlds=[worlds[i] for i in indices], layouts=[layouts[i] for i in indices])

    full = train(order)
    mid = len(order)//2
    half = train(order[:mid])["state"]
    tail = train(order[mid:], half)
    if full["state"] != tail["state"] or full["rows"][mid:] != tail["rows"]:
        raise ValueError("Calibration restart drift")
    return full["state"], digest(half)


def assess(gene, saved, worlds, **options):
    panel, layouts = cross(worlds)
    result = offline(gene, worlds=panel, saved=saved, layouts=layouts, **options)
    if saved and saved["weights"] != result["state"]["weights"]:
        raise ValueError("Exam changed pupil")
    correct, pairs, errors = [0]*6, [0]*6, []
    for i, (w, wiring, row) in enumerate(zip(panel, layouts, result["rows"], strict=True)):
        j = i % 6
        if row["report"] == w["target"]:
            correct[j] += 1
        else:
            errors.append([i//6, j, row["report"]])
        pairs[j] += sorted(wiring[p] for p in row["path"]) == [0, 1]
        for step in row["readings"][:-1]:
            if abs(reference(w)[wiring[step["delivered"]]]-step["value"]) > 1e-10:
                raise ValueError("Instrument mismatch")
    return dict(correct=correct, useful=pairs, trace=digest(result["rows"]), misses=errors[:10])


def grow(request, out):
    root = Path(out)
    root.mkdir(parents=True, exist_ok=False)
    save(root/"request.json", dict(request=request, operation="pandora/gauss_calibration.py",
         genome="gauss-v2", school=COUNT, layouts=LAYOUTS, budget=2, standard_reads=3))
    exam = cases(81001, 160, True)
    edge = cases(81002, 160, True, True)
    scores = {}
    for seed in SEEDS:
        gene = gauss.calibrated(seed)
        state, half = practice(seed, gene)
        save(root/f"pupil-{seed}.json", dict(gene=gene, state=state))
        old = json.loads((BASE/f"pupil-{seed}.json").read_bytes())
        scores[seed] = dict(half=half, live=assess(gene, state, exam),
                            old=assess(old["gene"], old["state"], exam),
                            stale=assess(gene, state, exam, stale=True),
                            newborn=assess(gene, None, exam),
                            split=assess(gene, state, exam, cut=dict(split=True)),
                            edge=assess(gene, state, edge))
        save(root/"scores.json", scores)
    return {s: {k:sum(v["correct"]) for k,v in row.items() if isinstance(v,dict)}
            for s,row in scores.items()}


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
    p.add_argument("--layout", type=int, choices=range(6), default=5)
    p.add_argument("--case", type=int, default=0)
    p.add_argument("--seed", type=int, choices=SEEDS, default=11)
    p.add_argument("--stale", action="store_true")
    p.add_argument("--edge", action="store_true")
    a = p.parse_args()
    w = cases(81002 if a.edge else 81001, 160, True, a.edge)[a.case]
    pupil = json.loads((ROOT/f"gauss/calibrated/pupil-{a.seed}.json").read_bytes())
    wiring = LAYOUTS[a.layout]
    r = offline(pupil["gene"], saved=pupil["state"], worlds=[w],
                layouts=[wiring], stale=a.stale)["rows"][0]
    print(json.dumps(dict(sockets=wiring, calibration=r["readings"][0]["field"][3:],
                          choices=r["path"], report=NAMES[r["report"]],
                          reference=NAMES[w["target"]], measurements=reference(w)), indent=2))
