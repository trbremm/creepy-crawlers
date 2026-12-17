"""Label-independent linear readout fit shared by the HighLife schools."""
import numpy as np


def fit(x, y):
    """Ridge-preconditioned corrections to examples inside a unit margin."""
    p = np.linalg.solve(x.T @ x + 1e-8*np.eye(x.shape[1]), x.T)
    w = p @ y
    first = int((x @ w * y <= 0).sum())
    for iteration in range(5000):
        margin = x @ w * y
        if margin.min() > .5:
            return w, first, iteration
        w += p @ (y*np.maximum(0, 1-margin))
    raise RuntimeError("Insufficient margin")
