"""Mendel card for motion-dependent decay in the Lumen ring."""
import json
from . import lumen


def write():
    return dict(format="lumen-release-v1", parent=lumen.write(),
                release=dict(halfSpeed=.5, fraction=.9))


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(write(), sort_keys=True):
        raise ValueError("Invalid Lumen release genome")
    return dict(lumen.grow(card["parent"]), release=card["release"].copy())
