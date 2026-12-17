"""#608. Run with OPENBLAS_NUM_THREADS=1. Only history sees the replay online."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numpy as np

from pandora.chorus_rhythm import H, setup, targets, evolve, inputs, fit
from volumes.chorus_slow import signals

OUT = Path(__file__).resolve().parents[1] / "chorus-arrow" / "irregular.json"


def history(states, start=None):
    """Independent leaky traces. Emit the previous value before updating."""
    m = np.zeros(states.shape[1]) if start is None else np.array(start, dtype=float)
    past = np.empty(states.shape, dtype=float)
    for t, x in enumerate(states):
        past[t] = m
        m += (np.abs(x) - m) / 64
    return past, m.tolist()


def augment(x, past):
    return np.column_stack((x, x * past))


def irregular(seed, n):
    rng = np.random.default_rng([seed, 9, 608])
    pulse = np.zeros(n)
    t = 0
    while t < n:
        pulse[t] = rng.choice([-4., 4.])
        t += rng.integers(23, 36) if (t // 1024) % 2 else rng.integers(7, 13)
    return pulse


def noise(board, draw, n):
    rng = np.random.default_rng([board["card"]["seed"], draw, 93])
    return board["card"]["noise"] * rng.standard_normal((n, len(board["idx"])))


def train(recipe, port, periods=(16, 8, 32)):
    b = recipe[0]
    blocks = []
    for period, draw, count in zip(periods, (1, 4, 5), (2390, 2389, 2389), strict=True):
        sig = signals(b, draw, H, (1, period))
        sig[1] = 4 * np.sign(sig[1])
        x = evolve(recipe, port, None, sig, noise(b, draw, H), "live")[0]
        y = targets(sig)
        if not blocks:
            original = fit(x, y)
        # Keep one discarded warmup for the original fit() interface.
        window = slice(-count, None) if blocks else slice(1024 + count)
        blocks.append((x[window], history(x)[0][window], y[window]))
    x, past, y = map(np.vstack, zip(*blocks))
    return original, fit(x, y), fit(augment(x, past), y)


def measure(x, beta, y):
    pred = x @ beta[:-1] + beta[-1]
    a, b = pred - pred.mean(0), y - y.mean(0)
    r = (a*b).sum(0)**2 / ((a*a).sum(0)*(b*b).sum(0) + 1e-12)
    return dict(fast=sum(r[:20]), pulse16=r[-2], pulse32=r[-1],
                events=np.count_nonzero(y[:, -2:], axis=0).tolist(),
                correct=(pred[:, -2:] * y[:, -2:] > 0).sum(0).tolist())


def trial(job):
    seed, port = job
    recipe = setup(seed, port)
    original, pooled, adaptive = train(recipe, port)
    board = recipe[0]
    sig = inputs(board, 9)[0]
    sig[1, H:] = irregular(seed, H)
    eps = noise(board, 9, 2*H)
    full = evolve(recipe, port, None, sig, eps, "live")[0]
    past = history(full)[0]

    # Rebuild both stateful pieces before the transition and replay the suffix.
    k = H - 37
    before, _, state, _ = evolve(recipe, port, None, sig[:, :k], eps[:k], "live")
    state, trace = json.loads(json.dumps([state, history(before)[1]]))
    resumed = evolve(recipe, port, state, sig[:, k:], eps[k:], "live")[0]
    np.testing.assert_array_equal(resumed, full[k:])
    np.testing.assert_array_equal(history(resumed, trace)[0], past[k:])

    x, m = full[H:], past[H:]
    shuffled = np.random.default_rng([seed, 608]).permutation(m)
    y = targets(sig)[H:]
    rows = dict(original=measure(x, original, y), pooled=measure(x, pooled, y))
    for arm, h in [("adaptive", m), ("frozen", m[0]), ("shuffled", shuffled)]:
        rows[arm] = measure(augment(x, h), adaptive, y)
    return dict(seed=seed, fast_port=port, restart_exact=True, rows=rows)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, [(s, p) for s in (121, 122, 123) for p in range(2)]))
    OUT.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
