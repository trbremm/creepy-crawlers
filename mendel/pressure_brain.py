"""Bounded development of two pressure senders and a plastic receiver."""
from itertools import product
from . import cajal, voice


def write(seed):
    return dict(cajal.branching(seed), format="pressure-v1", swelling=.32,
                mobility=.18, half_power=.005, gauge=29, ticks=[2,10],
                width=.37, exploration=.28, probe_rate=.09, verdict_rate=.13)


def duet(seed):
    return dict(write(seed), format="pressure-v2", gauge=42, width=.33)


def value(seed):
    return dict(duet(seed), format="pressure-v3", terminal_credit=True)


def grow(card):
    writer = {"pressure-v2":duet, "pressure-v3":value}.get(card.get("format"),write)
    gene = writer(card.get("seed"))
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid pressure genome")
    mesh = voice.grow(gene["lattice"])["voice"]
    return dict(gene=gene, tissue=mesh, probes=1, receptors=[0,24],
                sites=[100,124], motors=[0,2,4],
                centres=list(map(list, product(range(4), repeat=2))))
