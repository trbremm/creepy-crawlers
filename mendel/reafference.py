"""Grow a local active lattice on the same graph as the Voice springs."""
import json
from . import embryo


def write():
    return dict(format="motion-1", parent=embryo.write(), dt=.15, coupling=.08,
                bias=.46, variation=.1, feedback=.22, threshold=.11, impulse=1.)


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False)!=json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid motion genome")
    board=embryo.grow(card['parent'])
    return dict(mesh=board['stages'][-1],sites=board['sites'],g=card)
