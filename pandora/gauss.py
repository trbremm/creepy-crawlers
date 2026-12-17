"""Pandora's paired-run school. Only the isolated Node pupil acts."""
import argparse
import json
import math
from pathlib import Path
import random
from statistics import mean, stdev
import subprocess
import tempfile

from mendel import gauss
from .cajal_school import ROOT, WORKER, FILES, SEEDS, digest

NAMES = ["insufficient", "seed", "step", "both"]
INPUTS = ["pandora/gauss.mjs", "volumes/cajal_stop.mjs", "volumes/voice.mjs"]
LESSONS = 6000


def reference(w):
    # Closed sums for t and t^2, evaluated independently of Euler.
    def bias(n):
        return w["scale"] * (-1/(2*n) + (1/(6*n*n) if w["power"] == 2 else 0))
    sd = stdev(w["starts"])
    shift = abs(bias(w["n"]) - bias(2*w["n"]))
    return sd, shift, 0.


def cases(seed, count, exam=False, edge=False):
    rng = random.Random(seed)
    worlds = []
    for i in range(count):
        n = rng.choice([5, 7] if exam else [4, 8])
        def amplitude(on):
            if edge:
                return rng.uniform(.38, .62)
            return rng.uniform(.8, 1.15) if on else rng.uniform(0, .14)
        sigma = amplitude(i & 1)
        scale = amplitude(i & 2)*4*n*rng.choice([-1, 1])
        seeds = rng.sample(range(2**40), 24)
        w = dict(n=n, power=2 if exam else 1, scale=scale, seeds=seeds,
                 starts=[random.Random(s).gauss(0, sigma) for s in seeds])
        sd, shift, _ = reference(w)
        w["target"] = int(sd >= .5) + 2*int(shift >= .5)
        worlds.append(w)
    rng.shuffle(worlds)
    return worlds


def offline(gene, **job):
    board = gauss.grow(gene)
    if not job.get("teach"):
        job["worlds"] = [
            {"pairs": w["pairs"]} if "pairs" in w else
            {k: w[k] for k in ("starts", "scale", "power", "n")}
            for w in job["worlds"]]
    script = WORKER.replace(FILES[0], INPUTS[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in INPUTS],
           "--input-type=module", "-e", script]
    raw = json.dumps(dict(board=board, jobs=[job]), allow_nan=False).encode()
    reply = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=raw))
    if reply["attempts"]:
        raise RuntimeError("Hive disconnection failed")
    return reply["results"][0]


def score(worlds, rows, swap=False):
    counts = [[0]*4 for _ in NAMES]
    for w, row in zip(worlds, rows, strict=True):
        counts[w["target"]][row["report"]] += 1
        for step in row["readings"][:-1]:
            port = step["delivered"]
            expected = reference(w)[2-port if swap else port]
            if abs(step["value"] - expected) > 1e-10:
                raise ValueError("Instrument disagrees with independent reference")
    return dict(correct=sum(counts[i][i] for i in range(4)), confusion=counts,
                useful=sum(sorted(r["path"]) == ([1, 2] if swap else [0, 1]) for r in rows),
                purchases=mean(len(r["path"]) for r in rows))


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, allow_nan=False)+"\n", encoding="utf8")


def grow(request, out):
    root = Path(out)
    root.mkdir(parents=True, exist_ok=False)
    save(root/"request.json", dict(operation="pandora/gauss.py", request=request, body="Gauss", genome="mendel.gauss",
         tools=["Euler endpoint", "sample SD", "absolute paired mean", "repeat"],
         motors=NAMES, budget=2, lessons=LESSONS, hive=False))
    scores = {}
    exam = cases(100001, 160, True)
    edge = cases(100002, 160, True, True)
    save(root/"exam.json", exam)
    save(root/"edge.json", edge)
    for seed in SEEDS:
        gene = gauss.write(seed)
        school = cases(seed, LESSONS)
        def practice(batch, saved=None):
            return offline(gene, worlds=batch, teach=True, saved=saved)
        whole = practice(school)
        half = LESSONS//2
        checkpoint = root/f"half-{seed}.json"
        save(checkpoint, practice(school[:half])["state"])
        resumed = practice(school[half:], json.loads(checkpoint.read_text()))
        if resumed["state"] != whole["state"] or resumed["rows"] != whole["rows"][half:]:
            raise RuntimeError("Restart drift")
        frozen = whole["state"]
        save(root/f"pupil-{seed}.json", dict(gene=gene, state=frozen))
        summary = scores[seed] = dict(restarted=half, checkpoint=digest(frozen), network_attempts=0)
        for tag, options in [("live", {}), ("newborn", dict(saved=None)),
                             ("split", dict(cut=dict(split=True))), ("one", dict(budget=1)),
                             ("swap", dict(swap=True)), ("fixed", dict(fixed=True)), ("edge", {})]:
            worlds = edge if tag == "edge" else exam
            saved = options.pop("saved", frozen)
            result = offline(gene, worlds=worlds, saved=saved, **options)
            if saved and result["state"]["weights"] != saved["weights"]:
                raise RuntimeError("Exam changed contacts")
            rows = result["rows"]
            summary[tag] = score(worlds, rows, tag == "swap")
            summary[tag]["trace"] = digest(rows)
            if tag in ("live", "edge"):
                save(root/f"{tag}-{seed}.json", [[r["path"], r["report"]] for r in rows])
    save(root/"scores.json", scores)
    return {seed: {k:v["correct"] for k,v in s.items() if isinstance(v, dict)}
            for seed,s in scores.items()}


def verify(folder):
    root = Path(folder)
    request = json.loads((root/"request.json").read_bytes())["request"]
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp)/"replica"
        scores = grow(request, fresh)
        for path in fresh.glob("*.json"):
            if digest(json.loads(path.read_bytes())) != digest(json.loads((root/path.name).read_bytes())):
                raise ValueError(f"Replay mismatch in {path.name}")
    return dict(replayed=True, scores=scores)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--seed", type=int, default=11, choices=SEEDS)
    p.add_argument("--case", type=int, default=0)
    p.add_argument("--edge", action="store_true")
    p.add_argument("--budget", type=int, choices=[0, 1, 2], default=2)
    a = p.parse_args()
    tag = "edge" if a.edge else "exam"
    w = json.loads((a.directory/f"{tag}.json").read_text())[a.case]
    pupil = json.loads((a.directory/f"pupil-{a.seed}.json").read_text())
    row = offline(pupil["gene"], saved=pupil["state"], worlds=[w], budget=a.budget)["rows"][0]
    print(json.dumps(dict(row=row, report=NAMES[row["report"]], reference=NAMES[w["target"]],
                          measurements=reference(w)), indent=2))
