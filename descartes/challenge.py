"""Independent random interventions and conditional randomization of commands."""
import json
import numpy as np
from .reader import features
from .world import HERE, run


def supported(weights, actions, screen):
    # First row per trial is real. Ties with any surrogate fail the test.
    n, choices, ticks = actions.shape
    ids = features(actions.reshape(-1, ticks), np.repeat(screen, choices, axis=0))
    scores = weights[ids].sum(axis=1).reshape(n, choices)
    return scores[:, 0] > scores[:, 1:].max(axis=1)


def report(left, right):
    counts = np.bincount(left.astype(int) + 2 * right, minlength=4)
    return dict(zip(("neither", "left", "right", "both"), counts.tolist()))


def experiment(weights):
    rng = np.random.default_rng(20261215)
    a, b, c = rng.integers(4, size=(3, 1024, 64))
    left = run(np.column_stack((a[:, :32], b[:, 32:])))
    right = run(np.column_stack((b[:, :32], a[:, 32:])))
    other = run(c)
    echo = np.column_stack((np.zeros(len(a), int), left[:, :-1]))
    data = {}
    for start in (0, 32):
        commands = rng.integers(4, size=(len(a), 128, 32))
        commands[:, 0] = a[:, start:start+32]
        for width in (8, 32):
            def check(screen):
                return np.concatenate([
                    supported(weights, commands[i:i+64, :, :width],
                              screen[i:i+64, start:start+width])
                    for i in range(0, len(a), 64)])
            x, y = check(left), check(right)
            row = {"wired": report(x, y)}
            if start == 0:
                row.update(disconnected=report(check(other), y),
                           copy=report(x, x), echo=report(x, check(echo)))
            data[f"ticks_{start+1}_{start+width}"] = row
    return data


if __name__ == "__main__":
    models = json.loads((HERE / "weights.json").read_text())
    print(json.dumps({k: experiment(np.array(w)) for k, w in models.items()}, indent=2))
