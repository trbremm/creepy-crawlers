"""Read one slow pulse under a continuous fast stream. No fitted reader acts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from mendel import chorus
from volumes import chorus_arrow, chorus_slow

OUT = Path(__file__).resolve().parents[1] / "chorus-arrow" / "pulse.json"
ARMS = ("flat", "flat_end", "arrow", "loop", "arrow_wide", "flat_end_half", "arrow_half",
        "flat_half", "flat_leak", "arrow_fast_quiet", "arrow_pulse_quiet")


def trial(job):
    seed, arm = job
    card = chorus.write(points=600, seed=seed, arms=["fixed"])
    card.update(noise=.02, bias=.3)
    board = chorus.grow(card)
    subset = board["readout"]
    board["readout"] = np.arange(600)
    _, weights, _, mask = chorus_arrow.layered(board, 4, arm)
    if not arm.startswith("flat"):
        board["w"] = weights
    if arm.startswith("flat") and not arm.startswith("flat_end"):
        mask = None
    gains = {"flat_fast_quiet": (.5, 1), "arrow_fast_quiet": (.5, 1), "arrow_pulse_quiet": (1, .5)}
    tissue = "slow" if arm == "flat_leak" else "fast"
    runs = [chorus_slow.run(board, tissue, i, 9000, 1.5, inlet=mask,
                            slow=.3, stream_gains=gains.get(arm),
                            loudness=.3 if arm.endswith("_half") else .6) for i in (1, 2)]
    result = dict(seed=seed, arm=arm)
    for name, pick in (("300", subset), ("600", slice(None))):
        train, test = [dict(r, states=r["states"][:, pick]) for r in runs]
        fast, slow = chorus_slow.capacity(train, test)
        # Match the sparse-target fit but separately score only actual pulse arrivals.
        X, T = [np.column_stack((r["states"], np.ones(9000))) for r in (train, test)]
        A = X.T @ X
        A += 1e-4 * np.trace(A) / len(A) * np.eye(len(A))
        y, target = [np.roll(r["signal"][1], 16) for r in (train, test)]
        pred = T @ np.linalg.solve(A, X.T @ y)
        events = np.arange(336, len(T), 16)
        result[name] = dict(fast=sum(fast), slow=sum(slow), lag16=slow[0], lag32=slow[1],
                            correct=int(np.sum(pred[events]*target[events] > 0)), events=len(events))
    return result


FRESH = ("flat", "flat_half", "flat_fast_quiet", "arrow_half", "flat_leak")


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(trial, [(s, a) for s in (61, 62, 63) for a in ARMS]))
        fresh = list(pool.map(trial, [(s, a) for s in (81, 82, 83) for a in FRESH]))
    original = json.loads((OUT.parents[1] / "chorus-slow/slow.json").read_bytes())
    for r in rows:
        if r["arm"] in ("flat", "flat_leak"):
            tag = "fast" if r["arm"] == "flat" else "slow"
            ref = next(x for x in original if x["seed"] == r["seed"] and x["arm"] == tag)
            np.testing.assert_allclose([r["300"]["fast"], r["300"]["slow"]],
                                       ref["rows"][0]["per_level"], atol=1e-7, rtol=0)
    OUT.with_name("pulse-fresh.json").write_text(json.dumps(fresh, indent=2, allow_nan=False) + "\n", encoding="utf8")
    OUT.write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf8")
    for size in ("300", "600"):
        for arm in ARMS:
            group = [r[size] for r in rows if r["arm"] == arm]
            print(size, arm, {k: round(float(np.mean([r[k] for r in group])), 4) for k in group[0]})
