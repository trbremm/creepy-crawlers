"""A chorus volume that can grow one-way links, because a point feels being heard.

The card extends the growth genome of mendel/chorus_grow.py with one constant:
`keep_oneway`, how strongly a point prefers to close a reciprocal link over a one-way
one when both are weak. Everything else about the volume, the babble and the echo band
is the same, so the two runs are comparable.
"""
import numpy as np

from . import chorus
from . import chorus_grow

FORMAT = "chorus-valve-v1"


def write(points=600, seed=1, start=6, most=12, target=(.35, .75), episodes=20,
          babble=2000, loudness=.3, lags=(2, 3, 4, 5, 6), keep_oneway=.25):
    return dict(format=FORMAT, points=points, seed=seed, start=start, most=most,
                target=list(target), episodes=episodes, babble=babble, loudness=loudness,
                lags=list(lags), keep_oneway=keep_oneway, gain=1.5, noise=.02, bias=.3)


def grow(card):
    keys = ("points", "seed", "start", "most", "target", "episodes", "babble", "loudness",
            "lags", "keep_oneway")
    if (type(card) is not dict or card.get("format") != FORMAT
            or set(card) != set(write()) or card != write(**{k: card[k] for k in keys})):
        raise ValueError("Invalid valve recipe")
    if not 1 <= card["start"] <= card["most"]:
        raise ValueError("A point cannot start with more links than it may hold")
    base = chorus_grow.write(points=card["points"], seed=card["seed"], start=card["start"],
                             most=card["most"], target=tuple(card["target"]),
                             episodes=card["episodes"], babble=card["babble"],
                             loudness=card["loudness"], lags=tuple(card["lags"]))
    board = chorus_grow.grow(base)
    board["rule"]["keep_oneway"] = card["keep_oneway"]
    board["card"] = dict(board["card"], valve=card)
    return board
