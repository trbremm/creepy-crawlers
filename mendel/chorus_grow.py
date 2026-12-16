"""A chorus volume that grows its own links by listening to its own echo.

The card is the genome. It names the cloud, how many links a point starts with and
how many it may ever hold, and the growth rule's constants: how long to babble, how
loud, which lags count as "my own echo", and the band the echo should fall in. The
volume does the rest: no reader, no hive, nothing outside decides a link.
"""
import numpy as np

from . import chorus

FORMAT = "chorus-grow-v1"


def write(points=600, seed=1, start=6, most=12, target=(.35, .75), episodes=20,
          babble=2000, loudness=.3, lags=(2, 3, 4, 5, 6), moves=.08):
    return dict(format=FORMAT, points=points, seed=seed, start=start, most=most,
                target=list(target), episodes=episodes, babble=babble, loudness=loudness,
                lags=list(lags), moves=moves, gain=1.5, noise=.02, bias=.3)


def grow(card):
    keys = ("points", "seed", "start", "most", "target", "episodes", "babble", "loudness", "lags", "moves")
    if (type(card) is not dict or card.get("format") != FORMAT
            or set(card) != set(write()) or card != write(**{k: card[k] for k in keys})):
        raise ValueError("Invalid growth recipe")
    if not 1 <= card["start"] <= card["most"]:
        raise ValueError("A point cannot start with more links than it may hold")
    base = chorus.write(points=card["points"], seed=card["seed"], arms=["fixed"])
    base["noise"], base["bias"] = card["noise"], card["bias"]
    board = chorus.grow(base)
    k = card["most"]
    rng = np.random.default_rng([card["seed"], 77])
    # Every point keeps its k nearest neighbours as candidates and opens the first `start`.
    board["candidates"] = board["idx"]
    weights = rng.standard_normal((card["points"], k)) / k
    # Scale so that a point with every candidate open sits at spectral radius 1, as in
    # mendel/chorus.py: growth then moves the volume towards that ceiling, never past it.
    board["weights"] = weights / chorus._radius(board["candidates"], weights, rng)
    board["open"] = np.zeros((card["points"], k), dtype=bool)
    board["open"][:, :card["start"]] = True
    board["rule"] = {key: card[key] for key in
                     ("start", "most", "target", "episodes", "babble", "loudness", "lags", "moves", "gain")}
    board["card"] = dict(board["card"], grow=card)
    return board
