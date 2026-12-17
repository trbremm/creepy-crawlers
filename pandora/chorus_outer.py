"""Frozen sensory seams, fixed input replay. Run with python -m pandora.chorus_outer."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from mendel import chorus
from volumes import chorus_outer as seam, chorus_slow as slow

OUT = Path(__file__).resolve().parents[1] / "chorus-arrow" / "outer.json"
TICKS = 9000


def score(train, test):
    fast, pulse = slow.capacity(train, test)
    X, T = [np.column_stack((r["states"], np.ones(TICKS))) for r in (train, test)]
    A = X.T @ X
    A += 1e-4 * np.trace(A) / len(A) * np.eye(len(A))
    events = np.arange(336, TICKS, 16)
    row = dict(fast=sum(fast), fast_curve=fast, events=len(events))
    for delay, r2 in zip((16, 32), pulse):
        y, target = [np.roll(r["signal"][1], delay) for r in (train, test)]
        pred = T @ np.linalg.solve(A, X.T @ y)
        row[f"lag{delay}"] = r2
        row[f"correct{delay}"] = int(np.sum(pred[events] * target[events] > 0))
    return row


def trial(job):
    seed, reverse = job
    card = chorus.write(points=600, seed=seed, arms=["fixed"])
    card.update(noise=.02, bias=.3)
    board = chorus.grow(card)
    order = [1, 0] if reverse else [0, 1]
    samples = slow.signals(board, 3, 4096, (1, 16))[order]
    traces = {}
    for power in (1, 2):
        history = seam.calibrate(samples, power)
        traces[power] = {t: history[t-1].tolist() for t in (1, 256, 1024, 4081, 4096)}
    # Convert physical gains back to stream order for the replay interface.
    absolute, squared = [seam.sensitivity(np.array(traces[p][4096]))[order] for p in (1, 2)]
    common = np.sqrt(np.mean(absolute**2))  # equal raw mean square across streams
    arms = dict(fixed=[1, 1], manual=[.5, 1], absolute=absolute,
                exchanged=absolute[::-1], common=[common, common], squared=squared)
    rows = {}
    for arm, gains in arms.items():
        runs = [slow.run(board, "fast", i, TICKS, 1.5, stream_gains=gains,
                         reverse_ports=reverse) for i in (1, 2)]
        rows[arm] = dict(gains=list(gains), **score(*runs))
    return dict(seed=seed, fast_port=order.index(0), physical_load=traces, rows=rows)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, [(s, r) for s in (91, 92, 93) for r in (False, True)]))
    OUT.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    for arm in data[0]["rows"]:
        rows = [d["rows"][arm] for d in data]
        print(arm, np.mean([[r["fast"], r["lag16"], r["lag32"],
                             r["correct16"]/r["events"], r["correct32"]/r["events"]]
                            for r in rows], axis=0))
