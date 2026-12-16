"""Develop equal-size receptive fields from the two Horizon founders."""
from . import oriented


def write(parent):
    return dict(format="horizon-composition-v1", parent=parent,
                widths=[[1,1],[5,5],[1,5]], topologies=["joint","local"])


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(n) is not int for row in card["widths"] for n in row)):
        raise ValueError("Invalid receptive fields")
    board=oriented.grow(card["parent"])
    board["composition"]={k:v for k,v in card.items() if k!="parent"}
    return board
