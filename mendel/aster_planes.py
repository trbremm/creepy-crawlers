"""Context partitions learn their own directions from local return credit."""
import json
from . import aster_survival


def write():
    return dict(format="aster-planes-v1", parent=aster_survival.write(),
                reader=dict(vertices=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],
                            elastic=.36,plastic=.12,spread=.12,coupling=1.6,
                            support=3,mass=.8,separation=.20,depth=2,seed=631))


def grow(card):
    key = lambda v: json.dumps(v, sort_keys=True, allow_nan=False)
    if key(card)!=key(write()):
        raise ValueError("Invalid seam genome")
    board = aster_survival.grow(card["parent"])
    board["reader"] = card["reader"].copy()
    return board
