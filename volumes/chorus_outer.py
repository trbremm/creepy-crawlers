"""Independent boundary loads in raw signal units. No reader or board state."""
import numpy as np


def calibrate(samples, power=1, tau=256):
    """Start at rest. Each row is a physical port. Return the load history."""
    load = np.zeros(len(samples))
    alpha = -np.expm1(-1 / tau)
    history = []
    for sample in samples.T:
        load += alpha * (np.abs(sample)**power - load)
        history.append(load.copy())
    return np.array(history)


def sensitivity(load):
    return 1 / (1 + load)
