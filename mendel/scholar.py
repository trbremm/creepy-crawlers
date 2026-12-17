"""Developmental card and independent checker for a simulated fork pupil."""
from itertools import product

from . import cajal, voice


def write(seed=11):
    cajal.write(seed)
    return dict(format="mendel-pupil-v1", seed=seed, lattice=voice.write("spark"),
                initial=.04, clock=5, output_ticks=3, width=.29, initial_probe=.68,
                initial_report=.50, probe_rate=.12, verdict_rate=.16, exploration=.25)


def experimental(seed=11):
    return dict(write(seed), format="mendel-pupil-v2", exploration=.30)


def consolidation(seed=11):
    return dict(experimental(seed), format="mendel-pupil-v2-slow", plan_rate=.025)


def grow(card):
    if card.get("format") == "mendel-pupil-v2-slow":
        gene = consolidation(card["seed"])
        if cajal.canonical(card) != cajal.canonical(gene):
            raise ValueError("Invalid continuation")
        board = grow(experimental(card["seed"]))
        board["gene"] = gene
        board["extra"][0]["gene"]["verdict_rate"] = gene["plan_rate"]
        return board
    if card.get("format") == "mendel-pupil-v2":
        gene = experimental(card["seed"])
        if cajal.canonical(card) != cajal.canonical(gene):
            raise ValueError("Invalid experimenter")
        prior = grow(write(gene["seed"]))
        extra = []
        # Plan, choose a final switch and predict the resulting branch change.
        for i, size in enumerate((4, 3, 3)):
            coords = ([range(2)]*4 + [range(3)] if i == 0 else
                      [range(-1, 2)]*3 + [range(3)]*2)
            receptors = [0, 4, 20, 24, 12]
            extra.append(dict(gene=dict(gene, seed=gene["seed"]+3+i),
                              tissue=prior["banks"][0]["tissue"], receptors=receptors,
                              sites=[j+100 for j in receptors], centres=list(map(list, product(*coords))),
                              motors=list(range(0, 2*size, 2)), probes=0))
        return dict(gene=gene, banks=prior["banks"], extra=extra)
    gene = write(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid pupil genome")
    mesh = voice.grow(gene["lattice"])["voice"]
    banks = []
    for i, size in enumerate((9, 3, 8)):
        # No reply or one of eight messages, three switches, mounting cue,
        # and (on the two later passes) a request or efference copy.
        dims = [9, 2, 2, 2, 2] + ([3] if i else [])
        receptors = [0, 4, 20, 24, 12, 2][:len(dims)]
        banks.append(dict(gene=dict(gene, seed=gene["seed"]+i), tissue=mesh,
                          receptors=receptors, sites=[j+100 for j in receptors],
                          centres=list(map(list, product(*(range(d) for d in dims)))),
                          motors=list(range(0, 2*size, 2)), probes=int(i == 0)))
    return dict(gene=gene, banks=banks)


def inherit(left, right, seam):
    if (any(type(v) is not int or v not in range(8) for v in (left, right))
            or type(seam) is not int or seam not in (1, 2)):
        raise ValueError("Invalid toy parents")
    low = (1 << seam)-1
    return (left & low) | (right & ~low)


def fork(recipe, mirror, flip=None):
    if type(recipe) is not int or recipe not in range(8) or type(mirror) is not bool:
        raise ValueError("Invalid toy fork")
    if flip is not None:
        if type(flip) is not int or flip not in range(3):
            raise ValueError("Invalid switch")
        recipe ^= 1 << flip
    return sum(((recipe >> j) & 1) << (2-k if mirror else k)
               for j, k in enumerate((1, 2, 0)))
