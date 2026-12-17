"""Pandora grows and evaluates a one-probe specialist offline."""
import json
from pathlib import Path
import random
import subprocess

from mendel import cajal, turing
from .cajal_school import ROOT, WORKER, SEEDS, digest

GOAL = "Tell Turing and Gauss to grow their local versions through Pandora, each with his own genome, volumetric brain and school."
FILES = ["pandora/turing_school.mjs", "volumes/turing.mjs", "volumes/voice.mjs"]
LABELS = ["capacity evidence", "training evidence", "insufficient"]
SCHOOL = ROOT / "turing" / "school"


def case(peak, side, kind, variant=0):
    depths = [peak, peak-1]
    if side:
        depths.reverse()
    words = ["()" * variant + "(" * d + ")" * d + "()" * (variant % 3) for d in depths]
    return dict(words=words, depths=depths, capacity=peak-1 if kind == "cap" else peak,
                missing=peak if kind in ("gap", "stuck") else 0,
                residual=peak if kind == "stuck" else 0)


def reference(t):
    # Independent stack oracle enumerates both counterfactuals after the trial.
    pairs = []
    for word, depth in zip(t["words"], t["depths"], strict=True):
        stack, peak, closes = [], 0, set()
        for char in word:
            if char == "(":
                stack.append(char)
                peak = max(peak, len(stack))
            else:
                closes.add(len(stack))
                stack.pop()
        if stack or peak != depth:
            raise ValueError("Invalid probe")
        pairs.append([peak <= t["capacity"] and t[k] not in closes
                      for k in ("missing", "residual")])
    return pairs


def curriculum(seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(80):
        block = [dict(case(d, s, k), target=i) for d in (3, 4, 5) for s in range(2)
                 for i, k in enumerate(("cap", "gap", "clear"))]
        rng.shuffle(block)
        rows.extend(block)
    return rows


def exam():
    return [case(d, s, k, v) for d in (6, 8, 11) for v in range(1, 5)
            for s in range(2) for k in ("cap", "gap", "clear")]


def worker(board, jobs):
    turing.say_back(board)
    script = WORKER.replace("pandora/cajal_school.mjs", FILES[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
           "--input-type=module", "-e", script]
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(
        dict(board=board, jobs=jobs)).encode()))
    if result["attempts"]:
        raise ValueError("Network attempt")
    for job, out in zip(jobs, result["results"], strict=True):
        if not job.get("teach") and job["saved"] != out["state"]:
            raise ValueError("Exam changed pupil")
        for t, row in zip(job["trials"], out["rows"], strict=True):
            action = row["probe"]["action"]
            delivered = 1-action if job.get("cut", {}).get("swap") else action
            if (action != row["allowed"] or row["delivered"] != delivered or
                    reference(t)[delivered] != [row["before"], row["after"]]):
                raise ValueError("Probe mismatch")
    return result["results"]


def score(trials, rows):
    matrix = [[0]*3 for _ in LABELS]
    deep = 0
    for t, row in zip(trials, rows, strict=True):
        high = t["depths"].index(max(t["depths"]))
        deep += row["delivered"] == high
        pair = reference(t)[high]
        expected = 2 if pair[0] else int(pair[1])
        matrix[expected][row["report"]["action"]] += 1
    return dict(correct=sum(matrix[i][i] for i in range(3)), deep=deep, matrix=matrix)


def school(seed, codec=None):
    board = turing.grow(turing.write(seed) if codec is None else turing.packed(seed, codec))
    trials = curriculum(seed)
    mid = len(trials)//2
    whole, half, frozen = worker(board, [dict(trials=trials, teach=True),
        dict(trials=trials[:mid], teach=True), dict(trials=trials, teach=True, cut=dict(freeze=True))])
    state = whole["state"]
    tail, = worker(board, [dict(saved=half["state"], trials=trials[mid:], teach=True)])
    if tail["state"] != state or tail["rows"] != whole["rows"][mid:]:
        raise ValueError("Restart drift")
    tests = exam()
    arms = ["live", "freeze", "forget", "motor", "split", "swap", "restore"]
    jobs = [dict(saved=frozen["state"] if arm == "freeze" else state, trials=tests,
                 cut={arm: True} if arm in ("forget", "motor", "split", "swap") else {})
            for arm in arms]
    jobs.append(dict(saved=state, trials=[case(8, 1, "stuck", 1)]))
    *outputs, foil = worker(board, jobs)
    if outputs[0] != outputs[-1]:
        raise ValueError("Restoration drift")
    scores = {a: score(tests, o["rows"]) for a, o in zip(arms, outputs, strict=True)}
    return dict(genome=board["gene"], state=state, scores=scores,
                restart=dict(at=mid, suffix=digest(tail["rows"])), first=whole["rows"][0],
                traces={a: o["rows"][:6] for a, o in zip(arms, outputs, strict=True)},
                stuck=foil["rows"][0], exam_digest=digest(outputs[0]["rows"]))


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different Turing request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (str(name)+".json")
        if replay:
            if cajal.canonical(json.loads(path.read_bytes())) != cajal.canonical(data):
                raise ValueError("Replay mismatch "+str(name))
        else:
            path.write_text(json.dumps(data, allow_nan=False, indent=2)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/turing_school.py", request=request, scope="Turing",
                           body="Lab", seeds=SEEDS, budget=1, hardware=False, reports=LABELS))
    scores = {}
    for seed in SEEDS:
        result = school(seed)
        record(seed, result)
        scores[str(seed)] = {k: v["correct"] for k, v in result["scores"].items()}
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)


def demo(seed=11, peak=8, side=1, cut="live"):
    receipt = json.loads((SCHOOL / f"{seed}.json").read_bytes())
    board = turing.grow(receipt["genome"])
    kinds = ("cap", "gap", "clear", "stuck")
    tests = [case(peak, side, k, 1) for k in kinds]
    out, = worker(board, [dict(saved=receipt["state"], trials=tests, cut={cut: True})])
    return {k: dict(gauges=t["depths"], requested=row["probe"]["action"],
                    delivered=row["delivered"], readings=[row["before"], row["after"]],
                    report=LABELS[row["report"]["action"]])
            for k, t, row in zip(kinds, tests, out["rows"], strict=True)}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="One paired query per parser specimen")
    parser.add_argument("--seed", type=int, choices=SEEDS, default=11)
    parser.add_argument("--peak", type=int, choices=range(2, 33), default=8)
    parser.add_argument("--side", type=int, choices=(0, 1), default=1)
    parser.add_argument("--cut", choices=("live", "fixed", "swap", "forget", "motor", "split"),
                        default="live")
    print(json.dumps(demo(**vars(parser.parse_args())), indent=2))
