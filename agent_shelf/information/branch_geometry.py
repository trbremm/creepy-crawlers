"""Frozen radial placement shared by the school and attention compiler."""
import numpy as np

PATCHES = np.diag([.45, 1.45, 2.45])
CENTRES = np.arange(7)*.5


def links(rng, density, jitter=.05):
    n = round(8*density)
    fields = PATCHES[:, None] + rng.normal(0, jitter, (3, n, 3))
    cells = rng.normal(0, jitter, (n, 3))
    dist = np.linalg.norm(cells[:, None, None] - fields, axis=-1)
    return np.exp(-((dist[..., None]-CENTRES)/.42)**2).mean(axis=2)
