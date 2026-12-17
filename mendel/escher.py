"""Two four-level receptors and sixteen paired pen positions."""
from . import cajal, chomsky


def write(seed=11):
    return dict(chomsky.write(seed), format="escher-v1", capacity=4, alphabet=4, actions=16)


def grow(card):
    gene = write(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid Escher genome")
    board = chomsky.grow(chomsky.write(gene["seed"]))
    return dict(board, gene=gene, motors=list(range(gene["actions"])))


def say_back(board):
    if cajal.canonical(grow(board["gene"])) != cajal.canonical(board):
        raise ValueError("Escher growth drift")
    return board["gene"]
