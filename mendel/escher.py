"""Two four-level receptors and sixteen paired pen positions."""
from . import cajal, chomsky


def write(seed=11):
    return dict(chomsky.write(seed), format="escher-v1", capacity=4, alphabet=4, actions=16)


def scenes(seed=11):
    return dict(chomsky.write(seed), format="escher-scenes-v1", capacity=16, alphabet=12, actions=16)


def grow(card):
    writer = scenes if card.get("format") == "escher-scenes-v1" else write
    gene = writer(card["seed"])
    if cajal.canonical(card) != cajal.canonical(gene):
        raise ValueError("Invalid Escher genome")
    board = chomsky.grow(chomsky.write(gene["seed"]))
    return dict(board, gene=gene, motors=list(range(gene["actions"])))


def say_back(board):
    if cajal.canonical(grow(board["gene"])) != cajal.canonical(board):
        raise ValueError("Escher growth drift")
    return board["gene"]
