"""Change only pulse spacing. Reader fits are offline and never enter Boundary."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from pandora.chorus_return import H, setup, targets
from volumes.chorus_return import Boundary
from volumes.chorus_slow import signals

OUT = Path(__file__).resolve().parents[1] / "chorus-arrow" / "rhythm.json"
ARMS = ("live", "old", "constant", "cut")


def inputs(board, draw):
    # The 8-tick grid supplies identical signs wherever schedules coincide.
    fast, sparse = signals(board, draw, 2*H, (1, 8))
    grid = np.sign(sparse)*4
    old = np.stack((fast, grid))
    old[1, 8::16] = 0
    return old, grid


def evolve(recipe, reverse, start, sig, noise, arm, tape=None, record=False):
    cell = Boundary(*recipe)
    if start is not None:
        cell.restore(start)
    n = len(noise)
    ro = recipe[0]["readout"]
    states = np.empty((n, len(ro)), np.float32)
    trace = np.empty((n, 3))
    saved = np.empty_like(noise) if record else None
    mode = {"old": "tape", "constant": "tape", "cut": "input"}.get(arm, arm)
    for t, sample in enumerate(sig[[reverse, 1-reverse]].T):
        if record:
            saved[t] = np.abs(cell.x)
        source = tape[t] if arm == "old" else .5
        gain, drive = cell.step(sample, noise[t], mode, source)
        states[t] = cell.x[ro]
        trace[t] = gain[reverse].mean(), gain[1-reverse].mean(), drive @ drive / len(drive)
    assert np.isfinite(trace).all() and np.isfinite(states).all()
    return states, trace, cell.checkpoint(), saved


def fit(states, y):
    X = np.column_stack((states[1024:], np.ones(H-1024)))
    A = X.T @ X
    A += 1e-4 * np.trace(A)/len(A) * np.eye(len(A))
    return np.linalg.solve(A, X.T @ y[1024:])


def score(states, y, beta, trace, window):
    X, q, v = states[window], y[window], trace[window]
    pred = X @ beta[:-1] + beta[-1]
    a, b = pred-pred.mean(0), q-q.mean(0)
    r = (a*b).sum(0)**2 / ((a*a).sum(0)*(b*b).sum(0)+1e-12)
    return dict(fast=sum(r[:20]), pulse16=r[-2], pulse32=r[-1],
                events=np.count_nonzero(q[:, -2:], axis=0).tolist(),
                correct=(pred[:, -2:]*q[:, -2:] > 0).sum(0).tolist(),
                gains=v[:, :2].mean(0).tolist(), drive_rms=np.sqrt(v[:, 2].mean()))


def trial(job):
    seed, reverse = job
    recipe = setup(seed, reverse)
    board = recipe[0]
    rows = {str(p): {} for p in (8, 32)}
    refits = {}
    for draw in (1, 2):
        old, grid = inputs(board, draw)
        noise = board["card"]["noise"] * np.random.default_rng(
            [seed, draw, 93]).standard_normal((2*H, len(board["idx"])))
        prefix, _, start, _ = evolve(recipe, reverse, None, old[:, :H], noise[:H], "live")
        if draw == 1:
            original = fit(prefix, targets(old)[:H])
        prior, _, _, tape = evolve(recipe, reverse, start, old[:, H:], noise[H:], "live", record=True)
        replay = evolve(recipe, reverse, start, old[:, H:], noise[H:], "old", tape)[0]
        np.testing.assert_array_equal(prior, replay)
        for period in (8, 32):
            sig = old.copy()
            sig[1, H:] = 0
            sig[1, H::period] = grid[H::period]
            y = targets(sig)[H:]
            for arm in ARMS:
                states, trace, _, _ = evolve(recipe, reverse, start, sig[:, H:], noise[H:], arm, tape)
                if draw == 1:
                    refits[period, arm] = fit(states, y)
                    continue
                rows[str(period)][arm] = {
                    "early": score(states, y, original, trace, slice(1024)),
                    "late": score(states, y, original, trace, slice(1024, None)),
                    "refit": score(states, y, refits[period, arm], trace, slice(1024, None))}
    return dict(seed=seed, fast_port=reverse, rows=rows)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, [(s, r) for s in (111, 112, 113) for r in range(2)]))
    OUT.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
