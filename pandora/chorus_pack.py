"""Packing: how many bit streams fit in one volume, and does superposing beat separating?

Owner 2026-12-17 00:33 Amsterdam: "We could create overlapping streams. My dream of
packing harmonics might be something else", then "yes".

The harmonics run left the volume's memory horizon at about 9 bits whatever its size.
If that is one budget, K streams must divide it. This drives one cloud with K streams
at a matched total drive, three ways: superposed over every point (overlap), one region
a stream (segregated), and superposed on a volume grown by its own echo (grown).

Readers score afterwards on a fresh stream; nothing here acts.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from mendel import chorus_valve as valve_dna
from volumes import chorus_pack as pack
from volumes import chorus_grow as grower
from volumes import chorus_valve as valve
from .chorus import same, save

OP = "pandora/chorus_pack.py"
GOAL = "yes"
SEEDS = [41, 42, 43]
ARMS = ["overlap", "segregated", "grown"]
STREAMS = [1, 2, 3, 4, 6]
POINTS = 600
TICKS = 9000
GAIN = 1.5


def board_for(arm, seed):
    if arm == "grown":
        b = valve_dna.grow(valve_dna.write(points=POINTS, seed=seed))
        valve.develop(b, "directed")
        return grower.as_volume(b)
    card = dna.write(points=POINTS, seed=seed, arms=["fixed"])
    card["noise"], card["bias"] = .02, .3
    return dna.grow(card)


def one(job):
    seed, arm = job
    board = board_for(arm, seed)
    mode = "segregated" if arm == "segregated" else "overlap"
    rows = []
    for k in STREAMS:
        row = pack.measure(board, mode, k, TICKS, GAIN)
        row["streams"] = k
        rows.append(row)
    return dict(seed=seed, arm=arm, rows=rows)


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "pack.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's overlapping-streams request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, streams=STREAMS, points=POINTS,
                                     ticks=TICKS, gain=GAIN))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "pack.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different packing run")
    return dict(reproduced=len(sample))
