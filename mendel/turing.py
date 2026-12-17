"""Turing's bounded two-socket developmental card."""
from . import cajal, voice


def write(seed=11):
    if type(seed) is not int or not 1 <= seed < 2**31:
        raise ValueError("Invalid Turing seed")
    return dict(format="turing-v1", seed=seed, lattice=voice.write("spark"),
                sense_ticks=5, move_ticks=3, width=.24, explore=.18,
                probe_rate=.04, report_rate=.32, initial=.02)


def packed(seed, codec):
    if codec not in ("count", "parity"):
        raise ValueError("Invalid contact codec")
    return dict(write(seed), format="turing-v2", codec=codec)


def grow(card):
    gene = packed(card["seed"], card["codec"]) if "codec" in card else write(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid Turing genome")
    return dict(gene=gene, tissue=voice.grow(gene["lattice"])["voice"],
                receptors=[0, 24], sites=[100, 124], drive=[100, 112, 124],
                taps=[150, 162, 174])


def say_back(board):
    if cajal.canonical(grow(board["gene"])) != cajal.canonical(board):
        raise ValueError("Turing board drift")
    return board["gene"]
