"""The reach of each trace depends on material overlap."""
import json
from . import aster_timing


def write():
    return dict(format="aster-survival-v1", parent=aster_timing.write(),
                resonance=dict(depart=.35, return_at=.85, bandwidth=.65, prior=3.,
                               capacity=512, minimum=1e-14))


def grow(card):
    def canonical(v):
        return json.dumps(v, sort_keys=True, allow_nan=False)
    if canonical(card) != canonical(write()):
        raise ValueError("Invalid Aster survival genome")
    board = aster_timing.grow(card["parent"])
    board["resonance"] = card["resonance"].copy()
    return board
