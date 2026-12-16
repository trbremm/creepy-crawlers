"""Experimental sensory joins over the validated octet genome."""
from . import octets

ROUTES = {
    "serial": ["velocity"],
    "silent": ["zero","zero"],
    "shared": ["velocity","velocity"],
    "one": ["velocity","zero"],
    "axes": ["x","y"],
    "mirror": ["velocity","mirror"],
    "opposed": ["velocity","reverse"],
    "mixed": ["velocity","acceleration"],
    "accel": ["acceleration","acceleration"],
}


def grow(card):
    boards = octets.grow(card)
    if len(boards)!=32 or any(b!=boards[0] for b in boards):
        raise ValueError("Expected 32 identical founder volumes")
    return dict(format="octet-lobes-v1",volume=boards[0],count=32,routes=ROUTES,
                acceleration_scale=.45,join_ticks=1)
