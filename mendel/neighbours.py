"""Sparse directed joins. The parent still controls ordinary edit eligibility."""
from . import plastic_search


def write(parent):
    return dict(format="explorer-joins-v1",parent=parent,degree=3,gain=4.0)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["degree"]) is not int or type(card["gain"]) is not float):
        raise ValueError("Invalid topology recipe")
    board=plastic_search.grow(card["parent"])
    board.update(degree=card["degree"],gain=card["gain"])
    return board
