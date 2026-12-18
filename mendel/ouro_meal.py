"""A wider experimental temporal sheet with no vocabulary or fact addresses."""
import itertools
import json

from . import ouro_temporal


def write():
    return dict(format="ouro-meal-v1", founder=ouro_temporal.write(), width=36, depth=1)


def grow(card):
    clean = write()
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(clean, sort_keys=True):
        raise ValueError("unvalidated meal sheet")
    base = ouro_temporal.grow(clean["founder"])
    # Distribute a square lattice site's four-neighbour stiffness over all peers.
    n = clean["width"]
    mesh = {k: base["mesh"][k] for k in ("restore", "damping", "lateral")}
    mesh["lateral"] *= 4 / (n - 1)
    return dict(gene=dict(base["gene"], depth=clean["depth"]), mesh=mesh,
                sites=list(range(n)), edges=list(itertools.combinations(range(n), 2)))
