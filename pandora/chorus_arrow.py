"""The memory window as a length along a time axis of the volume.

Owner 2026-12-17 01:03 Amsterdam: "Also explore that in the time arrow of the
hypervolume." Tonight's finding: a volume's memory is a duration of about 8 ticks
whatever the input's rate, and a leak cannot lengthen it. The vernier line treats time
as a dimension, so this lays the cloud out in slices along a time axis, with links
forward only between neighbouring slices, and asks whether the window is a length along
that axis (volumes/chorus_arrow.py).

Arms: arrow (forward only, drive at slice 0), loop (the backward links restored),
flat (one slice, today's volume) and arrow_wide (the drive enters every slice, so the
slices cannot act as a delay line).
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus as dna
from volumes import chorus_arrow as arrow
from .chorus import same, save

OP = "pandora/chorus_arrow.py"
GOAL = "Also explore that in the time arrow of the hypervolume"
SEEDS = [71, 72, 73]
ARMS = ["arrow", "loop", "arrow_wide"]
SLICES = [4, 8, 16]
POINTS = 600
TICKS = 9000
GAIN = 1.5


def one(job):
    seed, arm = job
    card = dna.write(points=POINTS, seed=seed, arms=["fixed"])
    card["noise"], card["bias"] = .02, .3
    board = dna.grow(card)
    rows = [arrow.measure(board, "flat", 1, TICKS, GAIN)] if arm == ARMS[0] else []
    for s in SLICES:
        rows.append(arrow.measure(board, arm, s, TICKS, GAIN))
    return dict(seed=seed, arm=arm, rows=rows)


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "arrow.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's time-arrow request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, slices=SLICES, points=POINTS,
                                     ticks=TICKS, gain=GAIN))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "arrow.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different arrow run")
    return dict(reproduced=len(sample))
