"""Overlapping harmonics against inertial criticality (isolated material study).

Mendel writes a chorus card (cloud + harmonics as pitches), grows the board, and
the live volume (volumes/chorus.py) runs it in a world whose input switches
between quiet and loud. No hive, no LLM, no controller with a vote: a reader is
fitted afterwards only to measure what the volume kept.

Stages
  select: N=1000, seeds 1-3, every arm over centre gain x spread
  test:   the best setting of each arm (chosen on select) on fresh seeds 4-6
  big:    the same settings at N=4000 and N=16000, seeds 4-6
  eigen:  Jacobian spectrum and dynamical zeta at 1 at settled moments, N=1000
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from mendel import chorus as dna
from volumes import chorus as vol

OP = "pandora/chorus.py"
GOAL = ("that our criticality has too much inertia, I want to explore the moire and zeta and eigen of it all "
        "in different spaces, in the information domain, space domain, time. I think a big explosion would "
        "happen if many different harmonics could neatly overlap and guide boundaries to sustain productive criticality")
TICKS = 9000
CENTRES = [1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]
SPREADS = [.05, .15, .3, .6]
HARMONIC = ["time", "space", "moving", "moving_comm", "eigen", "shuffled", "incoherent", "noise", "walsh", "walsh_indep"]
MATCHED = (1.5, .3)
WINDOWS = ["quiet_early", "quiet_late", "loud_early", "loud_late"]


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def one(job):
    points, seed, arm, centre, spread = job
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    arms = [arm] if arm != "eigen" else ["eigen"]
    board = dna.grow(dna.write(points=points, seed=seed, spread=spread, arms=arms))
    if arm == "eigen" and board["modes"] is None:
        return None
    train = vol.run(board, arm, 1, TICKS, gain=centre, twin=False)
    snaps = (4400, 5900) if points <= 1000 else ()
    test = vol.run(board, arm, 2, TICKS, gain=centre, snapshots=snaps)
    row = dict(points=points, seed=seed, arm=arm, centre=centre, spread=spread,
               windows=vol.capacities(train, test, TICKS),
               aware=vol.capacities(train, test, TICKS, aware=True))
    if snaps:
        row["jacobian"] = {("quiet" if (t // vol.SWITCH) % 2 == 0 else "loud"): vol.jacobian_view(board, test["shots"][t])
                           for t in snaps}
    return row


def jobs_select():
    out = []
    for seed in (1, 2, 3):
        for c in CENTRES:
            out.append((1000, seed, "fixed", c, 0.0))
            for arm in HARMONIC:
                for s in SPREADS:
                    out.append((1000, seed, arm, c, s))
        for arm in ("homeo_slow", "homeo_fast"):
            out.append((1000, seed, arm, 1.0, 0.0))
    return out


def score(row):
    """Productive criticality across the changing world: mean over the four windows of memory + parity."""
    return float(np.mean([row["windows"][w]["memory"] + row["windows"][w]["parity"] for w in WINDOWS]))


def best_settings(rows):
    table = {}
    for r in rows:
        table.setdefault((r["arm"], r["centre"], r["spread"]), []).append(score(r))
    best = {}
    for (arm, c, s), v in table.items():
        m = float(np.mean(v))
        if arm not in best or m > best[arm][2]:
            best[arm] = (c, s, m)
    return best


def pool(jobs):
    with ProcessPoolExecutor(max_workers=int(os.environ.get("CHORUS_WORKERS", "4"))) as ex:
        return [r for r in ex.map(one, jobs, chunksize=1) if r is not None]


def build(folder, stages=("select", "test", "big")):
    folder = Path(folder)
    result = {}
    if "select" in stages:
        rows = pool(jobs_select())
        save(folder / "select.json", rows)
    else:
        rows = json.loads((folder / "select.json").read_bytes())
    best = best_settings(rows)
    save(folder / "best.json", {a: dict(centre=c, spread=s, select_score=m) for a, (c, s, m) in best.items()})
    result["best"] = {a: [c, s, round(m, 3)] for a, (c, s, m) in best.items()}
    # Fresh tests: each arm's selected setting, and every harmonic arm at a real moiré
    # (centre 1.5, spread .3) so the harmonics are tested at an amplitude where they show.
    settings = sorted({(a, c, s) for a, (c, s, _) in best.items()} | {(a, MATCHED[0], MATCHED[1]) for a in HARMONIC})
    if "test" in stages:
        test = pool([(1000, seed, a, c, s) for seed in (4, 5, 6) for a, c, s in settings])
        save(folder / "test.json", test)
    if "big" in stages:
        sizes = [int(v) for v in os.environ.get("CHORUS_SIZES", "4000,16000").split(",")]
        big = pool([(n, seed, a, c, s) for n in sizes for seed in (4, 5, 6) for a, c, s in settings])
        save(folder / "big.json", big)
    return result


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Use the owner's chorus request")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                    card=dna.write(), ticks=TICKS, centres=CENTRES, spreads=SPREADS,
                                    scope="Isolated material study. Harmonics are supplied by the genome; "
                                          "readers measure, they never act."))
    return build(path)


def same(a, b, tol=1e-6):
    """Equal up to floating-point noise: BLAS threads and machines change the last digits of the readers."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= tol * max(1.0, abs(a), abs(b))
    return a == b


def verify(folder):
    """Replay a sample of the select stage and allow rounding differences in numerical readouts."""
    folder = Path(folder)
    rows = json.loads((folder / "select.json").read_bytes())
    sample = [r for r in rows if r["seed"] == 1 and r["centre"] == 1.0 and r["spread"] in (0.0, .3)]
    again = pool([(r["points"], r["seed"], r["arm"], r["centre"], r["spread"]) for r in sample])
    if not same(json.loads(json.dumps(again)), sample):
        raise ValueError("Different chorus run")
    return dict(reproduced=len(sample))
