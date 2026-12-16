"""Run python -m descartes.tracking 0 switch 48, or omit arguments for the sweep."""
import json
import sys
import numpy as np
from .reader import features, index
from .challenge import supported
from .world import HERE, run


def track(w, commands, screen):
    # Reuse overlapping windows. Row 0 is the animal's action stream.
    n, choices, ticks = commands.shape
    ids = features(commands.reshape(-1, ticks), np.repeat(screen, choices, axis=0))
    cumulative = w[ids].reshape(commands.shape).cumsum(axis=2)
    first = index(4, commands[:, :, :-31], 2, screen[:, None, :-31])
    scores = w[first] + cumulative[:, :, 31:] - cumulative[:, :, :-31]
    # Treat roundoff in cumulative subtraction as a tie.
    hits = scores[:, 0] > scores[:, 1:].max(axis=1) + 1e-10
    for start in (0, 27, ticks-32):
        sl = slice(start, start+32)
        assert np.array_equal(hits[:, start], supported(w, commands[:, :, sl], screen[:, sl]))
    return hits


def worlds():
    rng = np.random.default_rng(20261216)
    n = 256
    commands = rng.integers(4, size=(n, 128, 104))
    other, spare = rng.integers(4, size=(2, n, 104))
    return commands, other, spare, rng.integers(40, 64, n), rng.integers(2, size=n)


def observe(w, inputs, mode):
    commands, other, spare, change, side = inputs
    a = commands[:, 0]
    before = np.arange(a.shape[1]) < change[:, None]
    old = run(a if mode == "keep" else np.where(before, a, spare))
    new = run(np.where(before, other, a) if mode == "switch" else other)
    left = np.where(side[:, None], new, old)
    right = np.where(side[:, None], old, new)
    # No change time, wiring or identity passes into track.
    return track(w, commands, left).astype(int) + 2 * track(w, commands, right)


def sweep(w):
    inputs = worlds()
    change, side = inputs[-2:]
    old, new = side + 1, 2 - side
    windows = {}
    for mode in ("keep", "switch", "cut"):
        decisions = observe(w, inputs, mode)
        windows[mode] = decisions[np.arange(len(side))[:, None],
                                  change[:, None] - 31 + np.arange(41)]
    switched = windows["switch"]
    first = np.argmax(np.column_stack((switched == new[:, None],
                                        np.ones(len(side), bool))), axis=1) + 1
    return dict(worlds=len(side), initial_left=int(sum(side == 0)),
                kept_correct_32=int(sum(windows["keep"][:, 31] == old)),
                switched_correct_32=int(sum(switched[:, 31] == new)),
                old_only_8=int(sum(switched[:, 7] == old)),
                first_new_median=float(np.median(first)), first_new_max=int(max(first)),
                missed_by_41=int(sum(first == 42)),
                cut_any_32=int(sum(windows["cut"][:, 31] != 0)),
                cut_any_32_to_41=int(sum((windows["cut"][:, 31:] != 0).any(axis=1))),
                first_world={k: "".join(".LR?"[i] for i in v[0]) for k, v in windows.items()})


if __name__ == "__main__":
    models = {k: np.array(v) for k, v in json.loads((HERE / "weights.json").read_text()).items()}
    if len(sys.argv) == 1:
        print(json.dumps({k: sweep(w) for k, w in models.items()}, indent=2))
    else:
        trial, mode, tick = sys.argv[1:]
        i, tick = int(trial), int(tick)
        if not (0 <= i < 256 and 32 <= tick <= 103 and mode in ("switch", "keep", "cut")):
            raise SystemExit("Use trial 0..255, switch/keep/cut, tick 32..103")
        inputs = [x[i:i+1] for x in worlds()]
        inputs[-2][:] = tick
        print("L left, R right, . neither, ? both. Bar marks intervention.")
        for k, w in models.items():
            line = "".join(".LR?"[j] for j in observe(w, inputs, mode)[0])
            print(k, line[:tick-31] + "|" + line[tick-31:])
