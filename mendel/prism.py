"""Prism inherits Aster's body and oriented memory."""
import json
from . import aster_resonance


def write():
    return dict(format="prism-v1", parent=aster_resonance.write(),
                flow=dict(hops=6, feedback=.04, stress=.02, decay=.8,
                          lower=.65, upper=1.45, base=.06, scale=.30))


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(write(), sort_keys=True):
        raise ValueError("Invalid Prism genome")
    board = aster_resonance.grow(card["parent"])
    board["flow"] = card["flow"].copy()
    return board
