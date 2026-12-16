"""A deformable phase lag at the memory receptor."""
import json
from . import aster_glands


def write():
    return dict(format="aster-timing-v1", parent=aster_glands.write(),
                timing=dict(rate=.42, floor=.00001, depth=.95, limit=3.14))


def grow(card):
    key = lambda x: json.dumps(x, sort_keys=True, allow_nan=False)
    if key(card) != key(write()):
        raise ValueError("Invalid Aster timing genome")
    board = aster_glands.grow(card["parent"])
    board["timing"] = card["timing"].copy()
    return board
