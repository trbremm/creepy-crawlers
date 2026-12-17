"""Physical shelf fixtures and stimulus schedule shared with the offline assay."""
import numpy as np
import torch
from itertools import product
from library import fieldpart

PART = "wave_invert_field_s2"
WINDOW = 512


def strip(n, seed, density):
    part = fieldpart.load(PART)
    return fieldpart.CloudStrip([None]+[part]*n, density, np.random.default_rng(seed),
                                sigma=.05, loop=True)


def warm(ring, n):
    # Same finite birth input as library.compose.Ring. Then only re-entry.
    h = ring.zeros(1)
    f = torch.zeros(1, 1, 2)
    snapshots = []
    for t in range(WINDOW+13):
        if t < n+1:
            f[0, 0, 0] = np.sin(np.pi*t/(n+1))
        else:
            f = out[:, -1:]
        h, out = ring.step(h, f)
        if t >= WINDOW and (t-WINDOW) % 4 == 0:
            snapshots.append(h.clone())
    return torch.cat(snapshots)


def sweep(common=False):
    """Sensory delays in ticks. Label +1 means equal adjacent steps modulo 16."""
    if common:
        return np.array([[0, 0, 0], [8, 8, 8]]), np.array([1, -1])
    rows = np.array([(a, (a+d) % 16, (a+2*d+8*q) % 16, 1-2*q)
                     for a, d, q in product(range(16), range(16), range(2))])
    return rows[:, :3], rows[:, 3]
