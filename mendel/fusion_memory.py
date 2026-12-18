"""Fusion 2. Preserve leaf identity and add a sensory prediction port per join."""
import json
from . import fusion


def write(face="ring"):
    return dict(format="fusion-memory-1", parent=fusion.write(face),
                temporal=dict(depth=8, rate=.32, leak=.003, grow=.045, prune=.012, floor=.004),
                tactile=dict(rate=.55, floor=.001, grow=.08, prune=.025, leak=.002))


def grow(card):
    clean = write(card["parent"]["face"])
    if json.dumps(clean, sort_keys=True) != json.dumps(card, sort_keys=True, allow_nan=False):
        raise ValueError("Unvalidated memory genome")
    stages = fusion.grow(clean["parent"])
    for mesh in stages:
        # Stable local ordering for the Ouroboros history at each leaf.
        mesh["edges"] = [[a,b,z,t] for a,b,z,t in mesh["edges"]]
    return dict(stages=stages, temporal=clean["temporal"], tactile=clean["tactile"])
