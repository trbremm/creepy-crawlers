"""A bounded interpreter for the Chomsky parser organ."""
from . import voice, cajal


def write(seed=11):
    cajal.write(seed)
    return dict(format="chomsky-v1", seed=seed, lattice=voice.write("spark"),
                capacity=32, alphabet=16, actions=19, width=.33,
                initial=.025, rate=.62, clock=5, output_ticks=3)


def grow(card):
    gene = write(card["seed"])
    if cajal.canonical(gene) != cajal.canonical(card):
        raise ValueError("Invalid Chomsky genome")
    return dict(gene=gene, tissue=voice.grow(gene["lattice"])["voice"],
                receptors=[0, 24], sites=[100, 124], motors=list(range(gene["actions"])))


def say_back(board):
    if cajal.canonical(grow(board["gene"])) != cajal.canonical(board):
        raise ValueError("Chomsky growth drift")
    return board["gene"]
