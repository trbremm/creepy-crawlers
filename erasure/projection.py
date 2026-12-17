"""Offline supervised compression of small binary inputs."""
from itertools import product
import numpy as np


def learn(x, y):
    """Fit up to two ternary directions by minimum weighted Gini impurity."""
    n, d = x.shape
    if not (1 <= d <= 9 and n and y.shape == (n,) and set(y) == {-1, 1}):
        raise ValueError("expected two sign classes and 1-9 binary inputs")
    if not np.isin(x, [0, 1]).all():
        raise ValueError("expected binary inputs")
    # Sign reversal renames bins. Search one representative, sparse ties first.
    candidates = np.array(list(product((-1, 0, 1), repeat=d)), dtype=np.int32)
    candidates = candidates[:len(candidates)//2]
    candidates = candidates[np.argsort(np.count_nonzero(candidates, axis=1), kind="stable")]
    codes = np.zeros(n, dtype=int)
    weights = []
    for _ in range(2):
        best = float("inf")
        stride = (codes.max()+1)*(2*d+1)
        for start in range(0, len(candidates), 256):
            block = candidates[start:start+256]
            idx = block @ x.astype(np.int32).T + d + codes*(2*d+1)
            idx += stride*np.arange(len(block))[:, None]
            size = stride*len(block)
            pos = np.bincount(idx[:, y>0].ravel(), minlength=size)
            neg = np.bincount(idx[:, y<0].ravel(), minlength=size)
            losses = (pos*neg / np.maximum(1, pos+neg)).reshape(len(block), -1).sum(axis=1)
            k = losses.argmin()
            if losses[k] < best:
                best, direction = losses[k], block[k]
            if best == 0:
                break
        weights.append(direction)
        _, codes = np.unique(codes*(2*d+1) + x @ direction, return_inverse=True)
        if best == 0:
            break
    w = np.stack(weights)
    votes = {}
    for key, label in zip(map(tuple, x @ w.T), y):
        votes[key] = votes.get(key, 0) + int(label)
    return w, votes


def predict(model, x):
    w, votes = model
    return np.sign([votes.get(tuple(row), 0) for row in x @ w.T])
