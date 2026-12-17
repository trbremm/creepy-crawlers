"""Time as an axis of the volume: is the memory window a length along it?

Tonight's finding is that a volume's memory is a duration of about 8 ticks whatever the
input's rate, and that a longer time constant (a leak) cannot lengthen it. The vernier
line treats time as a dimension. This lays the cloud out in `S` slices, one slice a step
along that axis, with links **forward only** between neighbouring slices (valves: no
loop crosses a boundary) and the ordinary neighbour links inside a slice. The drive
enters slice 0 alone.

If the memory is a duration, lengthening the axis should lengthen it, and slice s should
be best at delay s. Readers score afterwards on a fresh run; nothing here acts.
"""
import numpy as np


def layered(board, slices, arm):
    """Return (idx, w, slice_of_point, drive_mask) for a cloud cut into `slices` slices.

    Points keep their places; the slice index is a band of the x coordinate. Links are
    kept when they stay inside a slice, and between slices only in the forward direction
    (arm "arrow", "arrow_wide") or in both ("loop").
    """
    idx, w = board["idx"], board["w"].copy()
    n = len(idx)
    order = np.argsort(board["xyz"][:, 0])
    s_of = np.empty(n, dtype=int)
    for k, part in enumerate(np.array_split(order, slices)):
        s_of[part] = k
    mine = s_of[np.arange(n)[:, None]]           # the receiver's slice
    theirs = s_of[idx]                           # the sender's slice
    inside = mine == theirs
    forward = theirs == mine - 1                 # sender one slice behind the receiver
    backward = theirs == mine + 1
    keep = inside | forward | (backward if arm == "loop" else False)
    w = np.where(keep, w, 0.0)
    drive = np.ones(n) if arm == "arrow_wide" else (s_of == 0).astype(float)
    return idx, w, s_of, drive


def run(board, arm, slices, seed, ticks, gain, loudness=.6):
    idx, w, s_of, mask = layered(board, slices, arm)
    n = len(idx)
    rng = np.random.default_rng([board["card"]["seed"], seed, 101])
    bits = rng.choice(np.array([-1.0, 1.0]), ticks)
    inp = board["inp"] * mask
    inp = inp / (np.std(inp[mask > 0]) + 1e-12)   # matched drive whatever the mask keeps
    noise = np.random.default_rng([board["card"]["seed"], seed, 103])
    x = np.zeros(n)
    states = np.empty((ticks, n), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + loudness * bits[t] * inp + board["card"]["noise"] * noise.standard_normal(n)
        x = np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x
    return dict(states=states, bits=bits, slice=s_of, slices=slices)


def capacity(train, test, who=None, delays=30, ridge=1e-4):
    """r^2 per delay from a reader on the chosen points (all of them by default)."""
    pick = slice(None) if who is None else who
    X = np.hstack([train["states"][:, pick].astype(float), np.ones((len(train["states"]), 1))])
    Xt = np.hstack([test["states"][:, pick].astype(float), np.ones((len(test["states"]), 1))])
    A = X.T @ X
    A += ridge * np.trace(A) / len(A) * np.eye(len(A))
    Y = np.stack([np.roll(train["bits"], d) for d in range(1, delays + 1)], 1)
    beta = np.linalg.solve(A, X.T @ Y)
    P = (Xt @ beta)[delays + 2:]
    yt = np.stack([np.roll(test["bits"], d) for d in range(1, delays + 1)], 1)[delays + 2:]
    pc, yc = P - P.mean(0), yt - yt.mean(0)
    r2 = (pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)
    return [float(v) for v in r2]


def measure(board, arm, slices, ticks, gain):
    a = run(board, arm, slices, 1, ticks, gain)
    b = run(board, arm, slices, 2, ticks, gain)
    whole = capacity(a, b)
    per_slice = []
    for s in range(slices):
        who = a["slice"] == s
        curve = capacity(a, b, who)
        best = int(np.argmax(curve)) + 1
        per_slice.append(dict(slice=s, total=float(sum(curve)), best_delay=best,
                              best=float(max(curve))))
    return dict(slices=slices, arm=arm, curve=whole, total=float(sum(whole)),
                reach=int(sum(1 for v in whole if v > .1)), per_slice=per_slice)
