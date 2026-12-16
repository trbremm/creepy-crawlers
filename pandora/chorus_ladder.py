"""Round 2 of the chorus: harmonic ladders whose spacing is one ratio, in space, time and information.

Owner 2026-12-16 23:06-23:07 (Amsterdam): the frame needs a fundamental ratio, it should emerge
from the branching, the logical branching, turtles all the way down. Each ladder runs from its
domain's top (body width, switch period, one bit) to its grain (two neighbour spacings, two ticks,
eight bits), every level `ratio` finer, so bigger volumes hold more spatial levels. Ratio 2 is
the binary tree's own frame; the golden ratio, e and 3 are the comparison. The volume's own
branching is measured on the fixed-gain arm: activity branching exp(Lyapunov) and the decay
of its memory of older bits. Fresh seeds 7-9; nothing here was used to select round 1.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus as vol
from .chorus import TICKS, save

OP = "pandora/chorus_ladder.py"
GOAL = "finding the right frame and/or space must be difficult, it must need a fundamental ratio/law (turtles all the way)"
RATIOS = [1.618, 2.0, 2.718, 3.0]
SPREADS = [.15, .3]
SIZES = [1000, 4000, 16000]
SEEDS = [7, 8, 9]


def one(job):
    points, seed, arm, centre, spread, ratio = job
    board = dna.grow(dna.write(points=points, seed=seed, spread=spread, arms=[arm], ratio=ratio))
    train = vol.run(board, arm, 1, TICKS, gain=centre, twin=False)
    test = vol.run(board, arm, 2, TICKS, gain=centre)
    row = dict(points=points, seed=seed, arm=arm, centre=centre, spread=spread, ratio=ratio,
               windows=vol.capacities(train, test, TICKS), aware=vol.capacities(train, test, TICKS, aware=True),
               curve=vol.memory_curve(train, test, TICKS))
    if arm == "ladder":
        lad = board["ladder"]
        row["levels"] = dict(space=len(lad["waves"]), time=len(lad["periods"]), information=lad["blocks"])
    return row


def jobs():
    out = []
    for n in SIZES:
        for seed in SEEDS:
            out.append((n, seed, "fixed", 1.5, 0.0, None))
            out.append((n, seed, "moving", 1.5, .3, None))
            out += [(n, seed, "ladder", 1.5, s, r) for r in RATIOS for s in SPREADS]
    return out


def build(folder):
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs(), chunksize=1))
    save(Path(folder) / "ladder.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's ladder request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                    ratios=RATIOS, spreads=SPREADS, sizes=SIZES, seeds=SEEDS, ticks=TICKS))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "ladder.json").read_bytes())
    sample = [r for r in rows if r["points"] == 1000 and r["seed"] == 7 and r["spread"] in (0.0, .3)]
    again = [one((r["points"], r["seed"], r["arm"], r["centre"], r["spread"], r["ratio"])) for r in sample]
    if json.loads(json.dumps(again, sort_keys=True)) != json.loads(json.dumps(sample, sort_keys=True)):
        raise ValueError("Different ladder run")
    return dict(reproduced=len(sample))
