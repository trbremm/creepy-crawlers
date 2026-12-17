"""One uninterrupted lifetime, one intervention per specimen, unannounced rewiring."""
import json
from pathlib import Path
import random

from mendel import cajal
from .cajal_school import SEEDS, TRAIN, GOAL, panel, worker, digest

REQUEST = "Improve it more"
BLIND = 16


def stream(seed, fixed=False):
    rng = random.Random(3000 + seed)
    trials, blocks = [], []
    for i in range(6):
        size = 2 * rng.randint(24, 36)
        swap = not fixed and i % 2 == 0
        # Balance each subpanel separately so a constant answer scores half.
        block = panel(seed*1000 + i, size-BLIND, fresh=True, swap=swap)
        block += panel(seed*1000 + i + 100, BLIND, fresh=True, swap=swap)
        for t in block[-BLIND:]:
            t["blind"] = True
        blocks.append((len(trials), size, int(not swap)))
        trials.extend(block)
    return trials, blocks


def summarize(run, blocks):
    rows = run["rows"]
    summary = []
    for start, size, side in blocks:
        group = rows[start:start+size]
        tail = group[-BLIND:]
        if any(r[-1] for r in tail) or any(not r[-1] for r in group[:-BLIND]):
            raise ValueError("Wrong feedback window")
        summary.append(dict(useful=side, length=size,
                            first8=sum(r[1] == side for r in group[:8]),
                            last8=sum(r[1] == side for r in tail[-8:]),
                            blind=sum(r[0] == r[4] for r in tail),
                            correct=sum(r[0] == r[4] for r in group)))
    return dict(blocks=summary, digest=digest(rows))


def lifetime(seed):
    trials, blocks = stream(seed)
    fixed, stable = stream(seed, True)
    lessons = panel(seed + 100, TRAIN)
    gene = cajal.adaptive(seed)
    board = cajal.grow(gene)
    birth = dict(trials=lessons, teach=True)
    pupil, = worker(board, [birth])
    saved = pupil["state"]
    mid = blocks[2][0] + 13
    job = dict(saved=saved, trials=trials, teach=True)
    live, frozen, locked, steady, first = worker(board, [
        job, dict(job, cut={"freeze": True}), dict(job, cut={"freezeProbe": True}),
        dict(job, trials=fixed), dict(job, trials=trials[:mid])])
    rest, = worker(board, [dict(job, saved=first["state"], trials=trials[mid:])])
    if live["rows"] != first["rows"] + rest["rows"] or live["state"] != rest["state"]:
        raise ValueError("Restart drift")
    if any(r["rows"][0] != live["rows"][0] for r in (locked, frozen)):
        raise ValueError("Premature intervention")
    if locked["state"]["probe"] != saved["probe"] or any(
            frozen["state"][k] != saved[k] for k in ("probe", "report")):
        raise ValueError("Frozen weights moved")
    reference = json.loads((Path(__file__).resolve().parents[1] /
                            f"cajal/school/{seed}.json").read_bytes())
    original = cajal.grow(cajal.write(seed))
    previous, = worker(original, [birth])
    if previous["state"] != reference["checkpoint"] or digest(previous["rows"]) != reference["training_sha256"]:
        raise ValueError("Original school drift")
    old, old_fixed = worker(original, [dict(job, saved=previous["state"], trials=t)
                                       for t in (trials, fixed)])
    arms = {k: summarize(v, blocks) for k, v in
            dict(adaptive=live, frozen=frozen, locked=locked, original=old).items()}
    arms.update(stable=summarize(steady, stable), original_stable=summarize(old_fixed, stable))
    return dict(genome=gene, board_sha256=digest(board), trained=saved,
                training_sha256=digest(pupil["rows"]), restart=mid, final=live["state"],
                arms=arms, rows=live["rows"])


def demonstrate(seed, freeze=False, fixed=False):
    """Run the trained pupil again and expose every choice around the swaps."""
    if seed not in SEEDS:
        raise ValueError("Unknown founder")
    path = Path(__file__).resolve().parents[1] / f"cajal/reversal/{seed}.json"
    pupil = json.loads(path.read_bytes())
    board = cajal.grow(cajal.adaptive(seed))
    if digest(board) != pupil["board_sha256"]:
        raise ValueError("Different pupil")
    trials, blocks = stream(seed, fixed)
    run, = worker(board, [dict(saved=pupil["trained"], trials=trials, teach=True,
                               cut={"freezeProbe": freeze})])
    lines = ["Useful socket | choices with feedback / choices without feedback | blind correct"]
    for start, size, side in blocks:
        rows = run["rows"][start:start+size]
        moves = "".join("LR"[r[1]] for r in rows)
        score = sum(r[0] == r[4] for r in rows[-BLIND:])
        lines.append(f'{"LR"[side]} | {moves[:-BLIND]:<56} / {moves[-BLIND:]} | {score}/{BLIND}')
    return "\n".join(lines)


def study(request, folder, replay=False):
    if request != REQUEST:
        raise ValueError("Expected the recorded continuation request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name + ".json")
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError("Replay mismatch in " + name)
        else:
            path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False) + "\n",
                            encoding="utf8")

    record("request", dict(operation="pandora/cajal_reversal.py", request=request,
                           original=GOAL, body="Lab", seeds=SEEDS, hardware=False))
    record("genome", cajal.adaptive())
    totals = {}
    for seed in SEEDS:
        result = lifetime(seed)
        record(str(seed), result)
        for arm, data in result["arms"].items():
            total = totals.setdefault(arm, dict(first8=0, last8=0, blind=0, correct=0, length=0))
            for block in data["blocks"]:
                for key in total:
                    total[key] += block[key]
    record("scores", totals)
    return totals


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(REQUEST, folder, True)
