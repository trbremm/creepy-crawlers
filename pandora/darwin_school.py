"""Pandora's disconnected one-test trait school."""
import json
import random
import subprocess
from pathlib import Path

from mendel import darwin, cajal, scholar, voice
from .cajal_school import ROOT, WORKER, SEEDS, digest
from .cajal_stop import worlds

GOAL = "Do it. Tell the Darwin thread to grow local Darwin through Pandora with his own genome, volumetric brain and school."
FEE = .12
FILES = ["pandora/darwin_school.mjs", "mendel/darwin.mjs", "pandora/cajal_stop.mjs",
         "volumes/cajal_stop.mjs", "volumes/voice.mjs"]


def panel(seed, repeats, fresh=False, asymmetric=False):
    rng = random.Random(seed)
    layouts = worlds(seed, repeats*16, fresh)
    rows = []
    seam = 2 if fresh else 1
    low = (1 << seam)-1
    for _ in range(repeats):
        for recipe in ((2, 3, 4, 5) if asymmetric else (0, 1, 6, 7)):
            for mirror in (False, True):
                for target in range(2):
                    left = (recipe & low) | (rng.randrange(8) & ~low)
                    right = (recipe & ~low) | (rng.randrange(8) & low)
                    w = layouts.pop().copy()
                    del w["mask"]
                    rows.append(dict(w, parents=[left, right, seam], mirror=mirror, target=target,
                                     body=darwin.specimen(left, right, seam, mirror)))
    rng.shuffle(rows)
    return rows


def outcomes(w, reverse=False):
    # Independent phenotype check from parental bits, including the silent B modifier.
    bits = scholar.inherit(*w["parents"])
    def pair(code):
        a, c = 1-(code >> 2), 1-((code >> 1) & 1)
        if code & 1:
            a = c = max(a, c)
        return 2*a+c if w["mirror"] != reverse else a+2*c
    return [pair(bits ^ flip) for flip in (0, 1, 2, 4)]


def assess(w, edit):
    values = outcomes(w)
    start, end = values[0], values[edit]
    goal = start | (1 << w["target"])
    need = goal != start and goal in values
    return int(bool(edit) == need and (not need or end == goal)), int(bool((start ^ end) & (2 >> w["target"])))


def run(board, jobs):
    if digest(darwin.grow(board["gene"])) != digest(board):
        raise ValueError("Growth drift")
    data = dict(board=board, specimenMesh=voice.grow(voice.write("spark"))["voice"],
                jobs=[dict(job, fee=FEE) for job in jobs])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
           "--input-type=module", "-e", WORKER.replace("pandora/cajal_school.mjs", FILES[0])]
    raw = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(data).encode()))
    if raw["attempts"]:
        raise ValueError("Network attempt")
    for result, job in zip(raw["results"], jobs, strict=True):
        if "saved" in job and not job.get("teach") and result["state"]["weights"] != job["saved"]["weights"]:
            raise ValueError("Exam wrote contacts")
        for w, row in zip(job["trials"], result["rows"], strict=True):
            before, first, seen, back, edit, after, ok = row
            values = outcomes(w)
            copy = outcomes(w, job.get("cut", {}).get("reverse", False))
            if first in range(3):
                if (seen, back) != (copy[first+1], copy[0]):
                    raise ValueError("Spare or rollback drift")
            elif first != 3+edit or seen is not None or back is not None:
                raise ValueError("Illegal stop")
            if (before, after, ok) != (values[0], values[edit], assess(w, edit)[0]):
                raise ValueError("Trait drift")
    return raw["results"]


def reference(w):
    # Always flip switch 2 on a spare. Assume the two ends are independent
    # only if exactly one endpoint changes. Intended for symmetric starts.
    start, _, seen, _ = outcomes(w)
    delta = start ^ seen
    if start & (1 << w["target"]) or delta not in (1, 2):
        return 0
    return 2 if delta == 1 << w["target"] else 3


def score(panel, edits, tests):
    marks = [assess(w, e) for w, e in zip(panel, edits, strict=True)]
    correct, harm = map(sum, zip(*marks))
    return dict(n=len(panel), correct=correct, collateral=harm, tests=tests,
                stops=edits.count(0), net=round((correct-FEE*tests)/len(panel), 4))


def school(seed, replay):
    gene = darwin.write(seed)
    board = darwin.grow(gene)
    lessons = panel(seed+30000, 400)
    half = len(lessons)//2
    if replay:
        learned, = run(board, [dict(trials=lessons, teach=True)])
    else:
        first, = run(board, [dict(trials=lessons[:half], teach=True)])
        learned, = run(board, [dict(trials=lessons[half:], saved=first["state"], teach=True)])
        learned["examples"] = first["examples"]
        learned["rows"] = first["rows"] + learned["rows"]
    state = learned["state"]
    exam = panel(seed+40000, 8, True)
    new = panel(seed+50000, 8, True, True)
    arms = dict(live={}, no_test=dict(skip=True), mismatch=dict(reverse=True),
                deaf=dict(deaf=True), erase=dict(erase=True), split=dict(split=True), motor=dict(motor=True), restore={})
    jobs = {k: dict(trials=exam, saved=state, cut=v) for k, v in arms.items()}
    jobs.update(newborn=dict(trials=exam), asymmetric=dict(trials=new, saved=state))
    results = dict(zip(jobs, run(board, list(jobs.values())), strict=True))
    if results["live"] != results["restore"]:
        raise ValueError("Restore drift")
    scores = {}
    for name, result in results.items():
        rows = result["rows"]
        if name in ("mismatch", "deaf", "erase"):
            if [r[:2] for r in rows] != [r[:2] for r in results["live"]["rows"]]:
                raise ValueError("Future leaked")
        scores[name] = score(jobs[name]["trials"], [r[4] for r in rows], sum(r[1]<3 for r in rows))
    for label, cases in (("fixed", exam), ("fixed_asymmetric", new)):
        scores[label] = score(cases, list(map(reference, cases)), len(cases))
    return dict(genome=gene, board=digest(board), checkpoint=state, birth=learned["examples"], training=digest(learned["rows"]),
                panels=[digest(exam), digest(new)], scores=scores,
                traces={k: v["rows"] for k, v in results.items()}, examples=results["live"]["examples"])


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Wrong Darwin goal")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError("Replay drift in "+name)
        else:
            path.write_text(cajal.canonical(data)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/darwin_school.py", request=request, body="Lab",
                           hardware=False, seeds=SEEDS, budget=1, fee=FEE, restart=3200))
    scores = {}
    for seed in SEEDS:
        result = school(seed, replay)
        record(str(seed), result)
        scores[str(seed)] = result["scores"]
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
