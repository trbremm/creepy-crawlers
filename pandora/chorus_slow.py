"""Slow tissue: does a longer time constant hold what the fast volume cannot?

Owner 2026-12-17 01:01 Amsterdam: "Genome first! The method above all, no more
scaffolding", choosing the tissue-speed genome word. The word
`needs[].patience_ticks` claims that evidence outliving the volume's 8-tick window
needs slower tissue. The window was measured; the remedy was not. This measures it.

One leak a point (volumes/chorus_slow.py): x' = (1-a) x + a tanh(g W x + drive), with
a = 1 today's tissue. Both levels are driven as single-tick pulses, because a held bit
lets the input do the remembering. Arms: fast (a = 1), slow (a = leak everywhere),
mixed (half the points slow, split by position) and mixed_shuffled (the same count
scattered, the control for being a region). Two leaks, 0.3 and 0.05.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus_slow as slowvol
from .chorus import same, save

OP = "pandora/chorus_slow.py"
GOAL = "Genome first"
SEEDS = [61, 62, 63]
ARMS = ["fast", "slow", "mixed", "mixed_shuffled"]
LEAKS = [.3, .05]
POINTS = 600
TICKS = 9000
GAIN = 1.5


def one(job):
    seed, arm = job
    card = dna.write(points=POINTS, seed=seed, arms=["fixed"])
    card["noise"], card["bias"] = .02, .3
    board = dna.grow(card)
    rows = []
    for leak in LEAKS:
        row = slowvol.measure(board, arm, TICKS, GAIN, slow=leak)
        rows.append(row)
    return dict(seed=seed, arm=arm, rows=rows)


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "slow.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's genome-first request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, leaks=LEAKS, points=POINTS,
                                     ticks=TICKS, gain=GAIN))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "slow.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different slow-tissue run")
    return dict(reproduced=len(sample))
