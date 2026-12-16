"""Levels: one volume driven at several rates at once.

A level is a rate. Stream i changes every 2^i ticks, so level 0 is as fast as the
volume and level 4 changes once in sixteen ticks. Each level's capacity is counted in
its own time: delay d means d of *its* steps back, not d ticks.

Four ways to make the L streams:

  levels     rates 1, 2, 4, ... 2^(L-1), independent bits.
  equal      L independent streams, all at rate 1 (is it the rate or just the number?).
  slow_only  L independent streams, all at the slowest rate (the other end).
  nested     one signal seen at L rates: level i+1's bit is the majority of level i's
             bits inside its window, so the levels are a hierarchy, not L signals.
  scramble   the same nested bits with each slow level's sequence permuted, so every
             level keeps its own statistics and loses its alignment with the fast one.
             It is the control that separates "a slow level helps a fast one" from
             "a correlated drive is the fast signal injected twice".

All arms superpose every stream over every point at a matched total drive. The readers
score afterwards on a fresh run; nothing here acts.
"""
import numpy as np


def rates(arm, levels):
    if arm == "equal":
        return [1] * levels
    if arm == "slow_only":
        return [2 ** (levels - 1)] * levels
    return [2 ** i for i in range(levels)]


def streams(arm, levels, ticks, rng):
    """Returns the per-level bits in their own time, and the per-tick signal of each."""
    period = rates(arm, levels)
    bits, signal = [], []
    base = None
    for i, p in enumerate(period):
        steps = ticks // p + 1
        if arm in ("nested", "scramble") and base is not None:
            keep = (len(base) // (p // period[i - 1])) * (p // period[i - 1])
            blocks = base[:keep].reshape(-1, p // period[i - 1])
            b = np.sign(blocks.sum(1))
            b[b == 0] = 1.0
            if len(b) < steps:
                b = np.concatenate([b, rng.choice(np.array([-1.0, 1.0]), steps - len(b))])
        else:
            b = rng.choice(np.array([-1.0, 1.0]), steps)
        base = b if arm in ("nested", "scramble") else base if base is not None else b
        if arm == "scramble" and i:
            b = b[rng.permutation(len(b))]
        bits.append(b)
        signal.append(np.repeat(b, p)[:ticks])
    return period, bits, np.array(signal)


def run(board, arm, levels, seed, ticks, gain, loudness=.6):
    idx, w = board["idx"], board["w"]
    n = len(idx)
    rng = np.random.default_rng([board["card"]["seed"], seed, 71])
    period, bits, signal = streams(arm, levels, ticks, rng)
    ports = np.random.default_rng([board["card"]["seed"], 72]).standard_normal((levels, n))
    ports /= np.sqrt(levels)
    # Match the realized drive, so a correlated hierarchy is not simply louder.
    scale = loudness / (np.std(signal.T @ ports) + 1e-12) * np.sqrt(1.0)
    noise = np.random.default_rng([board["card"]["seed"], seed, 73])
    x = np.zeros(n)
    ro = board["readout"]
    states = np.empty((ticks, len(ro)), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + scale * (signal[:, t] @ ports) + board["card"]["noise"] * noise.standard_normal(n)
        x = np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x[ro]
    return dict(states=states, period=period, signal=signal,
                drive_std=float(np.std(scale * (signal.T @ ports))))


def capacity(train, test, delays=20, ridge=1e-4):
    """Per level, the sum of r^2 over delays 1..20 counted in that level's own steps."""
    X = np.hstack([train["states"].astype(float), np.ones((len(train["states"]), 1))])
    Xt = np.hstack([test["states"].astype(float), np.ones((len(test["states"]), 1))])
    A = X.T @ X
    A += ridge * np.trace(A) / len(A) * np.eye(len(A))
    out = []
    for k, p in enumerate(train["period"]):
        shifts = [d * p for d in range(1, delays + 1)]
        Y = np.stack([np.roll(train["signal"][k], s) for s in shifts], 1)
        beta = np.linalg.solve(A, X.T @ Y)
        cut = max(shifts) + 2
        P = (Xt @ beta)[cut:]
        yt = np.stack([np.roll(test["signal"][k], s) for s in shifts], 1)[cut:]
        pc, yc = P - P.mean(0), yt - yt.mean(0)
        r2 = (pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)
        out.append([float(v) for v in r2])
    return out


def by_ticks(train, test, back=20, ridge=1e-4):
    """The same reading, but every level asked for the same number of TICKS back, so a
    slow level is not penalised for having its steps far apart."""
    saved = train["period"], test["period"]
    train["period"] = test["period"] = [1] * len(train["period"])
    try:
        return capacity(train, test, delays=back, ridge=ridge)
    finally:
        train["period"], test["period"] = saved


def measure(board, arm, levels, ticks, gain):
    a = run(board, arm, levels, 1, ticks, gain)
    b = run(board, arm, levels, 2, ticks, gain)
    curves = capacity(a, b)
    ticks_curves = by_ticks(a, b)
    per = [float(sum(c)) for c in curves]
    per_ticks = [float(sum(c)) for c in ticks_curves]
    return dict(period=a["period"], per_level=per, total=float(sum(per)), curves=curves,
                per_level_ticks=per_ticks, total_ticks=float(sum(per_ticks)),
                drive_std=a["drive_std"])
