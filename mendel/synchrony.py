"""Shared lag contacts for two sensory pathways on the Voice board."""
import json
from . import proprioception


def write():
    return dict(format="synchrony-1",parent=proprioception.write(),
                mount=.03, depth=8, retention=.75, coherence=.6, floor=.18, transit=1)


def grow(card):
    if json.dumps(card,sort_keys=True,allow_nan=False)!=json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid synchrony genome")
    return dict(proprioception.grow(card['parent']),sync=card)
