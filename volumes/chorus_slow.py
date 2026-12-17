"""Slow tissue: one leak per point, so part of a volume can have a longer time constant.

The levels run measured the window and not the remedy: every input rate got the same
7-9 ticks of past, so a need that must outlive that needs slower tissue rather than a
slower input (the genome word `needs[].patience_ticks`). This tests the remedy.

The step gains one number a point:

    x' = (1 - a) x + a tanh(g W x + drive)

`a = 1` is the chorus volume unchanged; a smaller `a` is slower tissue, its time constant
about 1/a. Both levels are driven as single-tick pulses, because a held bit lets the input
do the remembering.

Readers score afterwards on a fresh run; nothing here acts.
"""
import numpy as np


def leaks(board, arm, slow=.2):
    """One leak a point: 1 is today's tissue, `slow` is slower."""
    n = len(board["idx"])
    if arm == "fast":
        return np.ones(n)
    if arm == "slow":
        return np.full(n, slow)
    a = np.ones(n)
    if arm == "mixed":                           # two regions, split by position
        a[board["xyz"][:, 0] < .5] = slow
    else:                                        # the same count, scattered
        rng = np.random.default_rng([board["card"]["seed"], 81])
        pick = rng.permutation(n)[:int((board["xyz"][:, 0] < .5).sum())]
        a[pick] = slow
    return a


def signals(board, seed, ticks, periods):
    rng = np.random.default_rng([board["card"]["seed"], seed, 91])
    sig = []
    for p in periods:                            # single-tick pulses, equal energy a step
        bits = rng.choice(np.array([-1.0, 1.0]), ticks // p + 2)
        s = np.zeros(ticks)
        s[::p] = bits[:len(s[::p])] * np.sqrt(p)
        sig.append(s)
    return np.array(sig)


def run(board, arm, seed, ticks, gain, periods=(1, 16), loudness=.6, slow=.2, *, inlet=None, stream_gains=None, reverse_ports=False):
    idx, w = board["idx"], board["w"]
    n = len(idx)
    a = leaks(board, arm, slow)
    sig = signals(board, seed, ticks, periods)
    ports = np.random.default_rng([board["card"]["seed"], 92]).standard_normal((len(periods), n))
    ports /= np.sqrt(len(periods))
    if reverse_ports:
        ports = ports[::-1].copy()
    if inlet is not None:
        ports *= inlet
    scale = loudness / (np.std(sig.T @ ports) + 1e-12)
    # Change one stream after calibration without rescaling the other.
    if stream_gains is not None:
        ports *= np.asarray(stream_gains)[:, None]
    noise = np.random.default_rng([board["card"]["seed"], seed, 93])
    x = np.zeros(n)
    ro = board["readout"]
    states = np.empty((ticks, len(ro)), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + scale * (sig[:, t] @ ports) + board["card"]["noise"] * noise.standard_normal(n)
        x = (1 - a) * x + a * np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x[ro]
    return dict(states=states, period=list(periods), signal=sig, slow_share=float((a < 1).mean()))


def capacity(train, test, delays=20, ridge=1e-4):
    """Per level, the sum of r^2 over 20 delays counted in that level's own steps."""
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


def measure(board, arm, ticks, gain, slow=.2):
    a = run(board, arm, 1, ticks, gain, slow=slow)
    b = run(board, arm, 2, ticks, gain, slow=slow)
    curves = capacity(a, b)
    per = [float(sum(c)) for c in curves]
    return dict(period=a["period"], per_level=per, total=float(sum(per)), curves=curves,
                slow_share=a["slow_share"], leak=slow)
