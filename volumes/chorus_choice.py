"""Frozen signed roll port on the live Chorus cloud. No trial labels at runtime."""
import numpy as np
from . import chorus_arrow as arrow


def compile_cloud(board, arm):
    idx, w, _, mask = arrow.layered(board, 1 if arm.startswith("flat") else 4, arm)
    if arm == "flat_thin":
        count = np.count_nonzero(arrow.layered(board, 4, "arrow")[1])
        rng = np.random.default_rng([board["card"]["seed"], 905])
        w.flat[rng.choice(w.size, w.size - count, replace=False)] = 0
    inp = board["inp"] * mask
    inp /= np.std(inp[mask > 0]) + 1e-12
    return dict(idx=idx, w=w, bias=board["bias"], inp=inp, noise=board["card"]["noise"])


def sense(net, x, light, velocity, jitter):
    # Signed light and measured x velocity (m/s) meet on the same axis.
    drive = net["bias"] + (.6 * light + velocity)[..., None] * net["inp"] + net["noise"] * jitter
    return np.tanh(1.5 * (net["w"] * x[..., net["idx"]]).sum(-1) + drive)


def school(net, seed, delays):
    # Same ridge rule as the probe, dropping all wraparound labels.
    bits = np.random.default_rng([seed, 1, 101]).choice([-1., 1.], 9000)
    rng = np.random.default_rng([seed, 1, 103])
    x = np.zeros_like(net["inp"])
    features = np.ones((len(bits), len(x) + 1))
    for t, bit in enumerate(bits):
        x = sense(net, x, bit, 0., rng.standard_normal(len(x)))
        features[t, :-1] = x
    start = max(delays)
    X = features[start:]
    Y = np.column_stack([bits[start-d:len(bits)-d] for d in delays])
    gram = X.T @ X
    gram += 1e-4 * np.trace(gram) / len(gram) * np.eye(len(gram))
    return np.linalg.solve(gram, X.T @ Y)


def motor(x, port):
    projection = x @ port[:-1] + port[-1]
    return projection, .8 * np.tanh(projection)
