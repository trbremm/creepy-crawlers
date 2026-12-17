"""Closed developmental grammar for the Gauss instrument bench."""
from itertools import product, permutations

from . import cajal, voice


def write(seed):
    return dict(cajal.branching(seed), format="gauss-v1", sockets=[0, 4, 20],
                lanes=7, levels=3)


def calibrated(seed):
    return dict(write(seed), format="gauss-v2", reference_sites=[24, 10, 14])


def refresh(seed):
    return dict(write(seed), format="gauss-v3", sockets=[0, 24], lanes=2,
                verdict_rate=.055, reader=calibrated(seed))


def grow(gene):
    if gene.get("format") == "gauss-v3":
        expected = refresh(gene.get("seed"))
        if cajal.canonical(gene) != cajal.canonical(expected):
            raise ValueError("Invalid Gauss refresh genome")
        return dict(gene=expected, reader=grow(expected["reader"]),
                    tissue=voice.grow(expected["lattice"])["voice"],
                    receptors=expected["sockets"], sites=[100, 124], probes=0,
                    motors=[0, 2], centres=list(map(list, product(range(3), repeat=2))))
    if gene.get("format") == "gauss-v2":
        expected = calibrated(gene.get("seed"))
        if cajal.canonical(gene) != cajal.canonical(expected):
            raise ValueError("Invalid Gauss calibration genome")
        board = grow(write(expected["seed"]))
        ports = board["receptors"] + expected["reference_sites"]
        centres = [c + list(ref) for c in board["centres"]
                   for ref in permutations(range(expected["levels"]))]
        return dict(board, gene=expected, receptors=ports,
                    sites=[i+100 for i in ports], centres=centres)
    expected = write(gene.get("seed"))
    if cajal.canonical(gene) != cajal.canonical(expected):
        raise ValueError("Invalid Gauss genome")
    ports = expected["sockets"]
    return dict(gene=expected, tissue=voice.grow(expected["lattice"])["voice"],
                receptors=ports, sites=[i+100 for i in ports], probes=len(ports),
                motors=[2*i for i in range(expected["lanes"])],
                centres=list(map(list, product(range(expected["levels"]), repeat=len(ports)))))
