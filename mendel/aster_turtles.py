"""A bounded recursive harmonic reader on every oriented Aster bond."""
import json
from . import aster_survival


def write():
    return dict(format="aster-turtles-v1", parent=aster_survival.write(),
                reader=dict(vertices=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],
                            ports=[[1,2],[3,4]], elastic=.36, plastic=.12,
                            spread=.12, conflict=.08, threshold=2.5,
                            retention=.96, depth=2, coupling=.20))


def grow(card):
    def canonical(v):
        return json.dumps(v, sort_keys=True, allow_nan=False)
    if canonical(card) != canonical(write()):
        raise ValueError("Invalid nested reader genome")
    board = aster_survival.grow(card["parent"])
    board["reader"] = card["reader"].copy()
    return board
