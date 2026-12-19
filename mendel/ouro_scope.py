"""Symmetric relative coordinate fields above a validated Ouroboros reflex."""
import json
from . import ouro_reflex


def write():
    return dict(format="ouro-scope-v1", founder=ouro_reflex.write(), widths=[1,3,5],
                radius=36, rate=.22, split_error=.55)


def grow(card):
    clean = write()
    if json.dumps(card,sort_keys=True,allow_nan=False) != json.dumps(clean,sort_keys=True):
        raise ValueError("unvalidated scope card")
    return dict(brain=ouro_reflex.grow(clean["founder"]), gene=clean)
