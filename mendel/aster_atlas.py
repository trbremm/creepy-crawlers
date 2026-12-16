"""Closed developmental recipe. No choice or direction is inherited."""
import json
from . import aster_receptors


def write():
    return dict(format="aster-atlas-v1", parent=aster_receptors.write(),
                atlas=dict(inputs=16, seed=5963, depth=2, signal=.8, rate=.12,
                           maps=["plane", "circle", "product"]))


def grow(card):
    key = lambda v: json.dumps(v, sort_keys=True, allow_nan=False)
    if key(card) != key(write()):
        raise ValueError("Invalid Aster atlas")
    board = aster_receptors.grow(card["parent"])
    board["atlas"] = card["atlas"].copy()
    return board
