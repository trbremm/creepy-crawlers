"""A dormant eligibility trace and a continuous receptive field over elapsed time."""
import json
from . import aster_timing


def write():
    return dict(format="aster-resonance-v1", parent=aster_timing.write(),
                resonance=dict(depart=.35, return_at=.85, bandwidth=.65, prior=3.,
                               capacity=512, blind_period=7))


def grow(card):
    def canonical(v):
        return json.dumps(v, sort_keys=True, allow_nan=False)
    if canonical(card) != canonical(write()):
        raise ValueError("Invalid Aster resonance genome")
    board = aster_timing.grow(card["parent"])
    board["resonance"] = card["resonance"].copy()
    return board
