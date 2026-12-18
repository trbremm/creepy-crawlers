"""Mendel grammar for an experimental Voice prediction sheet."""
import json
from . import voice


def write():
    return dict(format="temporal-sheet-v1", founder=voice.write("spark"),
                depth=8, rate=.32, leak=.003, grow=.045, prune=.012, floor=.004)


def grow(card):
    clean = write()
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(clean, sort_keys=True):
        raise ValueError("unvalidated temporal sheet")
    mesh = voice.grow(clean["founder"])["voice"]
    nx, ny, nz = mesh["shape"]
    base = nx * ny * (nz - 1)
    edges = [[a-base, b-base] for a, b, *_ in mesh["edges"] if min(a,b) >= base]
    return dict(gene=clean, mesh=mesh, sites=list(range(base, base+nx*ny)), edges=edges)
