"""Valves: can a volume grow a one-way link if a point feels being heard?

Owner 2026-12-17 00:28-00:32 Amsterdam: "Can't this be used for valves?", then
"But yes, run your experiment", then two uses: inhibiting a reflex while walking,
and polarizing flow.

The growth rule of pandora/chorus_grow.py had one sense, a point's own echo, which
counts round trips and so cannot see a link it only sends on. Here a point also feels
how much it is listened to (the open weight leaving it), which needs no loop. With it
a point grows towards whoever is least listened to and closes a reciprocal link before
a one-way one, which turns a two-loop into a valve.

Arms: directed (the two-sense rule), echo (last night's one-sense rule), random (the
same number of moves on random points and random candidates), none (the sparse start)
and full (every candidate open). Scored on the single-stream world as before and on a
two-stream world where each half hears its own bits.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus_valve as dna
from volumes import chorus_grow as grower
from volumes import chorus_valve as valve
from .chorus import same, save

OP = "pandora/chorus_valve.py"
GOAL = "But yes, run your experiment"
SEEDS = [31, 32, 33]
ARMS = ["directed", "echo", "random", "none", "full"]
TICKS = 9000


def one(job):
    seed, arm = job
    card = dna.write(points=600, seed=seed, start=12 if arm == "full" else 6,
                     episodes=0 if arm in ("none", "full") else 20)
    board = dna.grow(card)
    mode = "none" if arm in ("none", "full") else arm
    history = valve.develop(board, mode)
    row = dict(seed=seed, arm=arm, history=history, card=card)
    row.update(grower.score(board, ticks=TICKS))
    row["final"] = valve.counts(board)
    row["streams"] = valve.two_stream_score(board, TICKS)
    row["open_per_point"] = [int(v) for v in board["open"].sum(1)]
    return row


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "valve.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's experiment request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, ticks=TICKS, card=dna.write()))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "valve.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different valve run")
    return dict(reproduced=len(sample))
