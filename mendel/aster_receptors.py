"""A permissive sensory surface and a local rule for receptor expression."""
import json
from . import aster_survival


def write():
    return dict(format="aster-receptors-v1", parent=aster_survival.write(),
                receptors=dict(elastic=.32, plastic=.16, baseline=.06, retention=.97,
                               support=10, evidence=1.5, release=.25, coupling=.65,
                               spaces=["body","local","inside","mixed","relation"],
                               jobs=["motion","credit"]))


def grow(card):
    key = lambda v: json.dumps(v, sort_keys=True, allow_nan=False)
    if key(card)!=key(write()):
        raise ValueError("Invalid receptor genome")
    board = aster_survival.grow(card["parent"])
    board["receptors"] = card["receptors"].copy()
    return board
