"""Self-growth: a volume that opens and closes its own links by its own echo.

Owner 2026-12-17 00:10 and 00:15 Amsterdam: "I want this to guide self growth ultimately",
then: do it right after, autonomously.

Each point starts with 6 of its 12 candidate links. In an episode the world is quiet and
every point babbles with its own noise; each point measures how much of its own state
comes back to it 2 to 6 ticks later. Too little and it opens its next candidate link, too
much and it closes its weakest one. Nothing outside the volume chooses: the babble, the
measurement and the move are all the point's own. Readers only score, afterwards.

Arms: echo (the rule), random (the same number of moves on random points), none (the
sparse start left alone) and full (every candidate open, the ceiling).
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mendel import chorus_grow as dna
from volumes import chorus_grow as grower
from .chorus import same, save

OP = "pandora/chorus_grow.py"
GOAL = "I want this to guide self growth ultimately"
SEEDS = [21, 22, 23]
ARMS = ["echo", "random", "none", "full"]
TICKS = 9000


def one(job):
    seed, arm = job
    card = dna.write(points=600, seed=seed, start=12 if arm == "full" else 6,
                     episodes=0 if arm in ("none", "full") else 20)
    board = dna.grow(card)
    history = grower.develop(board, "none" if arm in ("none", "full") else arm)
    row = dict(seed=seed, arm=arm, history=history, card=card)
    row.update(grower.score(board, ticks=TICKS))
    row["open_per_point"] = [int(v) for v in board["open"].sum(1)]
    return row


def build(folder):
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    save(Path(folder) / "growth.json", rows)
    return dict(rows=len(rows))


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's self-growth request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                     seeds=SEEDS, arms=ARMS, ticks=TICKS, card=dna.write()))
    return build(path)


def verify(folder):
    rows = json.loads((Path(folder) / "growth.json").read_bytes())
    sample = [r for r in rows if r["seed"] == SEEDS[0]]
    again = [one((r["seed"], r["arm"])) for r in sample]
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different growth run")
    return dict(reproduced=len(sample))
