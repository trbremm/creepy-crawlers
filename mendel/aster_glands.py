"""A closed developmental extension of Aster."""
import json
from . import aster


def write():
    return dict(format="aster-glands-v1", parent=aster.write(),
                caps=dict(fraction=.25, diffusion=.8, learning=.4, regularizer=.002,
                          reach=1., base_hz=1., detune_hz=.33, depth=.8))


def grow(card):
    def canonical(v):
        return json.dumps(v, sort_keys=True, allow_nan=False)
    if canonical(card) != canonical(write()):
        raise ValueError("Invalid Aster gland genome")
    board = aster.grow(card["parent"])
    board["caps"] = card["caps"].copy()
    return board
