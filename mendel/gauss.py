"""Closed developmental grammar for the Gauss instrument bench."""
from itertools import product

from . import cajal, voice


def write(seed):
    return dict(cajal.branching(seed), format="gauss-v1", sockets=[0, 4, 20],
                lanes=7, levels=3)


def grow(gene):
    expected = write(gene.get("seed"))
    if cajal.canonical(gene) != cajal.canonical(expected):
        raise ValueError("Invalid Gauss genome")
    ports = expected["sockets"]
    return dict(gene=expected, tissue=voice.grow(expected["lattice"])["voice"],
                receptors=ports, sites=[i+100 for i in ports], probes=len(ports),
                motors=[2*i for i in range(expected["lanes"])],
                centres=list(map(list, product(range(expected["levels"]), repeat=len(ports)))))
