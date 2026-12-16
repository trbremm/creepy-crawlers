"""Levels: one volume driven at several rates at once, and a hierarchy against its control.

Owner 2026-12-17 00:43 Amsterdam: "really go deep into this, the brain thinking at
different levels is my philosopher's stone".

A level is a rate: stream i changes every 2^i ticks. Five arms (volumes/chorus_levels.py):
levels (rates 1..2^(L-1)), equal (every stream fast), slow_only (every stream slow),
nested (one signal seen at L rates, each slow level the majority of the one below), and
scramble (nested's bits with the slow levels permuted, the control for alignment).

Every arm drives the volume equally hard: the ports are divided by the realized drive's
own standard deviation. Capacity is read two ways, in a level's own steps and in ticks.
Readers score afterwards on a fresh run; nothing here acts.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus_levels as lv
from .chorus import same, save

OP = "pandora/chorus_levels.py"
GOAL = "really go deep into this"
SEEDS = [51, 52, 53]
ARMS = ["levels", "equal", "slow_only", "nested", "scramble"]
LEVELS = [2, 3, 4, 5]
POINTS = 600
TICKS = 9000
GAIN = 1.5


def board_for(seed):
    card = dna.write(points=POINTS, seed=seed, arms=["fixed"])
    card["noise"], card["bias"] = .02, .3
    return dna.grow(card)


def one(job):
    seed, arm = job
    board = board_for(seed)
    rows = []
    for levels in LEVELS:
        row = lv.measure(board, arm, levels, TICKS, GAIN)
        row["levels"] = levels
        rows.append(row)
    return dict(seed=seed, arm=arm, rows=rows)


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "levels.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's levels request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, levels=LEVELS, points=POINTS,
                                     ticks=TICKS, gain=GAIN))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "levels.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different levels run")
    return dict(reproduced=len(sample))
