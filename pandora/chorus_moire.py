"""Two delay ladders at once: a moire in the time axis rather than in the gain.

Owner 2026-12-17 01:17 Amsterdam, after the time-arrow result: "I also sense that this
opens another opportunity for moire".

Memory lives in position along a time axis (chorus-arrow/README.md), not in the gain,
which is where every earlier moire in this project was tried. Two interleaved slicings
give a point a position on each ladder; with coprime pitches the pair repeats only after
p*q steps. Arms: each pair against a single ladder of p+q slices (the same thinning) and
one of p*q slices (the same number of cells), and non-coprime pairs as the control that
separates two ladders from two *interfering* ladders. The `rings` arm closes both ladders
with added return links, because a ladder that never comes back round can have no beat.
"""
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus_moire as moire
from .chorus import same, save

OP = "pandora/chorus_moire.py"
GOAL = "I also sense that this opens another opportunity for moire"
SEEDS = [81, 82, 83]
PAIRS = [(2, 3), (3, 4), (3, 5), (4, 5), (4, 6), (4, 8)]
POINTS = 600
TICKS = 9000
GAIN = 1.5


def one(job):
    seed, p, q = job
    card = dna.write(points=POINTS, seed=seed, arms=["fixed"])
    card["noise"], card["bias"] = .02, .3
    board = dna.grow(card)
    return dict(seed=seed, p=p, q=q, coprime=math.gcd(p, q) == 1,
                moire=moire.measure(board, p, q, TICKS, GAIN),
                rings=moire.measure(board, p, q, TICKS, GAIN, per_cell=False, wrap=True),
                single_cells=moire.measure(board, 1, p*q, TICKS, GAIN, per_cell=False),
                single_slices=moire.measure(board, 1, p+q, TICKS, GAIN, per_cell=False))


def build(folder):
    jobs = [(seed, p, q) for seed in SEEDS for p, q in PAIRS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "moire.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's moire request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, pairs=[list(x) for x in PAIRS], points=POINTS,
                                     ticks=TICKS, gain=GAIN))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "moire.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0] and (r["p"], r["q"]) == PAIRS[0]]
    again = [one((r["seed"], r["p"], r["q"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different moire run")
    return dict(reproduced=len(sample))
