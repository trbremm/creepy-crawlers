"""Mendel grammar for a three-conductance Voice contact."""
from . import return_seams


def write(seed):
    return dict(return_seams.write(seed), contact=dict(
        format="local-gate-v1", fit_interval=64, trials=24, rent=.001, initial=[0, 0, 0, 0]))


def grow(gene):
    import json
    clean = write(gene["seed"])
    if json.dumps(gene, sort_keys=True) != json.dumps(clean, sort_keys=True):
        raise ValueError("unvalidated contact genome")
    board = return_seams.grow(return_seams.write(gene["seed"]))
    board["gene"] = clean
    return board
