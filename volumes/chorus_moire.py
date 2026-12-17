"""Two delay ladders at once: a moire in the time axis rather than in the gain.

The arrow run found that memory lives in position along a time axis: the delay a point
is best at is where it sits, and feeding the volume at one end is the mechanism. Two
interleaved slicings with coprime pitches give a point a position on each ladder, and
the pair of positions repeats only after p*q steps. So p+q slices' worth of thinning
could cover p*q of past, which is the vernier door (L142) in time instead of in a ring.

Every earlier moire in this project modulated gain, which is not where memory lives.

Readers score afterwards on a fresh run; nothing here acts.
"""
import numpy as np


def cells(board, p, q):
    """Each point's position on the two ladders: a band of x (pitch p) and of y (pitch q)."""
    n = len(board["idx"])
    a = np.empty(n, dtype=int)
    b = np.empty(n, dtype=int)
    for axis, pitch, out in ((0, p, a), (1, q, b)):
        order = np.argsort(board["xyz"][:, axis])
        for k, part in enumerate(np.array_split(order, pitch)):
            out[part] = k
    return a, b


def wiring(board, p, q, wrap=False):
    """Keep links inside a cell and between cells that step forward on either ladder.

    With `wrap`, the last slice of each ladder feeds the first, so the ladders are rings
    and a cell's pair of positions recurs with period p*q: the vernier door (L142) in
    time. Without it a ladder never comes back round, so there is no beat and the delay
    of a cell is only its distance from the cell the drive enters.
    """
    idx, w = board["idx"], board["w"]
    a, b = cells(board, p, q)
    mine_a, mine_b = a[np.arange(len(a))[:, None]], b[np.arange(len(b))[:, None]]
    their_a, their_b = a[idx], b[idx]
    same = (their_a == mine_a) & (their_b == mine_b)
    step_a = (their_a == mine_a - 1) & (their_b == mine_b)
    step_b = (their_b == mine_b - 1) & (their_a == mine_a)
    keep = same | step_a | step_b
    idx, w = idx, np.where(keep, w, 0.0)
    if not wrap:
        return idx, w, a, b
    # Closing a ladder is not a fold of space: a point in the last slice has no spatial
    # neighbour in the first, so the return link must be added. Each point of slice 0 is
    # given one sender from the last slice, the nearest in the other two coordinates, at
    # the same weight scale as its other links.
    extra_i, extra_w = [], []
    scale = np.abs(w[w != 0]).mean() if (w != 0).any() else 0.0
    rng = np.random.default_rng([board["card"]["seed"], 131])
    for ladder, (mine_l, pitch) in enumerate(((a, p), (b, q))):
        other = b if ladder == 0 else a
        col_i = np.arange(len(a))
        col_w = np.zeros(len(a))
        first = np.nonzero(mine_l == 0)[0]
        last = np.nonzero(mine_l == pitch - 1)[0]
        if len(last):
            for i in first:
                d = np.linalg.norm(board["xyz"][last] - board["xyz"][i], axis=1)
                near = last[np.argsort(d)]
                pick = [j for j in near if other[j] == other[i]]
                col_i[i] = (pick[0] if pick else near[0])
                col_w[i] = scale * rng.choice([-1.0, 1.0])
        extra_i.append(col_i)
        extra_w.append(col_w)
    idx = np.hstack([idx, np.stack(extra_i, 1)])
    w = np.hstack([w, np.stack(extra_w, 1)])
    return idx, w, a, b


def run(board, p, q, seed, ticks, gain, loudness=.6, wrap=False):
    idx, w, a, b = wiring(board, p, q, wrap)
    n = len(idx)
    rng = np.random.default_rng([board["card"]["seed"], seed, 121])
    bits = rng.choice(np.array([-1.0, 1.0]), ticks)
    mask = ((a == 0) & (b == 0)).astype(float)   # the drive enters one cell
    if mask.sum() == 0:
        mask = (a == 0).astype(float)
    inp = board["inp"] * mask
    inp = inp / (np.std(inp[mask > 0]) + 1e-12)
    noise = np.random.default_rng([board["card"]["seed"], seed, 123])
    x = np.zeros(n)
    states = np.empty((ticks, n), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + loudness * bits[t] * inp + board["card"]["noise"] * noise.standard_normal(n)
        x = np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x
    return dict(states=states, bits=bits, a=a, b=b, p=p, q=q)


def capacity(train, test, who=None, delays=60, ridge=1e-4):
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


def measure(board, p, q, ticks, gain, per_cell=True, wrap=False):
    one = run(board, p, q, 1, ticks, gain, wrap=wrap)
    two = run(board, p, q, 2, ticks, gain, wrap=wrap)
    whole = capacity(one, two)
    out = dict(p=p, q=q, cells=p*q, slices=p+q, wrap=wrap, curve=whole, total=float(sum(whole)),
               reach=int(sum(1 for v in whole if v > .1)))
    if per_cell:
        rows = []
        for ca in range(p):
            for cb in range(q):
                who = (one["a"] == ca) & (one["b"] == cb)
                if who.sum() < 4:
                    continue
                curve = capacity(one, two, who)
                rows.append(dict(a=ca, b=cb, points=int(who.sum()),
                                 best_delay=int(np.argmax(curve)) + 1, best=float(max(curve))))
        out["per_cell"] = rows
    return out
