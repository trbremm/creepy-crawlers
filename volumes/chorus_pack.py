"""How many bit streams fit in one volume?

The harmonics run left one number standing: the volume's memory horizon, about 9 bits,
the same at 1k, 4k and 16k points. If that is the volume's forgetting and not a property
of its input, then K streams must share one budget and packing cannot buy capacity.

Two ways to put K streams into one cloud, at the same total drive:

  overlap      each stream has its own random input vector over every point, so the
               streams are superposed in one state.
  segregated   the points are split into K regions and each stream drives one region,
               so the streams share the wiring but not the input.

The readers only score, afterwards, on a fresh stream; nothing here acts.
"""
import numpy as np

from . import chorus as vol
from . import chorus_grow as grow


def run(board, mode, streams, seed, ticks, gain, loudness=.6):
    """Drive the volume with K streams at a matched total drive. Returns states and bits."""
    idx, w = board["idx"], board["w"]
    n = len(idx)
    rng = np.random.default_rng([board["card"]["seed"], seed, 61])
    bits = rng.choice(np.array([-1.0, 1.0]), (streams, ticks))
    if mode == "overlap":                       # every stream over every point
        ports = np.random.default_rng([board["card"]["seed"], 62]).standard_normal((streams, n))
        ports /= np.sqrt(streams)
    else:                                       # one region a stream, by position along x
        order = np.argsort(board["xyz"][:, 0])
        ports = np.zeros((streams, n))
        for k, part in enumerate(np.array_split(order, streams)):
            ports[k, part] = board["inp"][part] * np.sqrt(streams)
    noise = np.random.default_rng([board["card"]["seed"], seed, 63])
    x = np.zeros(n)
    ro = board["readout"]
    states = np.empty((ticks, len(ro)), dtype=np.float32)
    for t in range(ticks):
        drive = board["bias"] + loudness * (bits[:, t] @ ports) + board["card"]["noise"] * noise.standard_normal(n)
        x = np.tanh(gain * (w * x[idx]).sum(1) + drive)
        states[t] = x[ro]
    return dict(states=states, bits=bits)


def capacity(train, test, delays=30, ridge=1e-4):
    """Sum of r^2 over delays 1..30, per stream, from a reader fitted on another run."""
    X = np.hstack([train["states"].astype(float), np.ones((len(train["states"]), 1))])
    Xt = np.hstack([test["states"].astype(float), np.ones((len(test["states"]), 1))])
    A = X.T @ X
    A += ridge * np.trace(A) / len(A) * np.eye(len(A))
    out = []
    for k in range(len(train["bits"])):
        Y = np.stack([np.roll(train["bits"][k], d) for d in range(1, delays + 1)], 1)
        beta = np.linalg.solve(A, X.T @ Y)
        P = (Xt @ beta)[delays + 2:]
        yt = np.stack([np.roll(test["bits"][k], d) for d in range(1, delays + 1)], 1)[delays + 2:]
        pc, yc = P - P.mean(0), yt - yt.mean(0)
        r2 = (pc * yc).sum(0) ** 2 / ((pc * pc).sum(0) * (yc * yc).sum(0) + 1e-12)
        out.append([float(v) for v in r2])
    return out


def measure(board, mode, streams, ticks, gain):
    curves = capacity(run(board, mode, streams, 1, ticks, gain),
                      run(board, mode, streams, 2, ticks, gain))
    per = [float(sum(c)) for c in curves]
    return dict(per_stream=per, total=float(sum(per)), curves=curves,
                horizon=[float(sum(c) ) for c in curves])
