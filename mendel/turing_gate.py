"""Mendel grammar for a three-conductance Voice contact."""
from . import return_seams


def write(seed):
    return dict(return_seams.write(seed), contact=dict(
        format="local-gate-v1", fit_interval=64, trials=24, rent=.001, initial=[0, 0, 0, 0]))


def interrupted(seed):
    gene = write(seed)
    gene["contact"].update(probe=.02, initial_scale=.1, rate=.002, persistence=.47, gain=.4)
    return gene


def grow(gene):
    import json
    clean = (interrupted if "probe" in gene["contact"] else write)(gene["seed"])
    if json.dumps(gene, sort_keys=True) != json.dumps(clean, sort_keys=True):
        raise ValueError("unvalidated contact genome")
    board = return_seams.grow(return_seams.write(gene["seed"]))
    board["gene"] = clean
    return board
