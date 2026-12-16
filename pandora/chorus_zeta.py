"""Round 3: zeta as a factorization, and what it does not see.

Owner 2026-12-17 00:00 Amsterdam: "What about the zeta function and factorability?"

A volume's dynamical zeta is an Euler product over its prime loops, so two parts
that share no loop have a zeta that is the product of theirs. The defect
log|det(I - J)| - log|det(I - J_A)| - log|det(I - J_B)| is what the crossing loops
contribute. Each half of the cloud hears its own bit stream; a reader fitted
afterwards on one half's points measures what it knows about the other half's bits.

Arms, all on the same volume (links are zeroed, the geometry and every point stay):
  across  f   cut a fraction f of the links that cross the plane, both directions
  oneway  f   cut only crossing links that carry B into A, so no loop can cross
              while every A-to-B path stays (f = 1 removes every crossing loop)
  random  f   cut as many links as "across f" would, anywhere (the control)
"oneway 1.0" and "random 0.5" cut about the same number of links.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus_loops as loops
from .chorus import same, save

OP = "pandora/chorus_zeta.py"
GOAL = "What about the zeta function and factorability?"
POINTS = 600
TICKS = 9000
GAIN = 1.5
SEEDS = [11, 12, 13]
ARMS = ([("across", f) for f in (0.0, .25, .5, .75, 1.0)]
        + [("oneway", f) for f in (.5, 1.0)]
        + [("random", f) for f in (.25, .5, 1.0)])


def one(job):
    seed, mode, fraction = job
    board = dna.grow(dna.write(points=POINTS, seed=seed, arms=["fixed"]))
    side = loops.halves(board)
    cut, removed, crossing_links = loops.cut(board, mode, fraction, seed)
    fac = loops.factorization(loops.dense(cut), side)
    train = loops.two_streams(cut, 1, TICKS, GAIN)
    test = loops.two_streams(cut, 2, TICKS, GAIN)
    return dict(seed=seed, mode=mode, fraction=fraction, removed=removed,
                crossing_links=crossing_links, points=POINTS,
                zeta=fac, crosstalk=loops.crosstalk(train, test))


def build(folder):
    jobs = [(seed, mode, f) for seed in SEEDS for mode, f in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "zeta.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's zeta question")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     points=POINTS, ticks=TICKS, gain=GAIN, seeds=SEEDS,
                                     arms=[[m, f] for m, f in ARMS]))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "zeta.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0] and r["fraction"] in (0.0, 1.0)]
    again = [one((r["seed"], r["mode"], r["fraction"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different zeta run")
    return dict(reproduced=len(sample))
