"""A deformable coordinate chart for each local question."""
import json
from . import aster_receptors


def write():
    return dict(format="aster-chart-v1", parent=aster_receptors.write(),
                chart=dict(inputs=16, seed=5963, step=.36, elasticity=.35,
                           readRate=.12, signal=.8, curvature=2.))


def grow(card):
    key = lambda v: json.dumps(v, sort_keys=True, allow_nan=False)
    if key(card)!=key(write()):
        raise ValueError("Invalid Aster chart")
    board = aster_receptors.grow(card["parent"])
    board["chart"] = card["chart"].copy()
    return board
