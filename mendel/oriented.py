"""Mendel develops two opposed surfaces from a single site law."""
from . import horizon


def write(parent, fine=False):
    card = dict(format="oriented-horizon-v1", parent=parent, contacts=1024, founder=1729,
                fingers=6, width=.05, retention=.985, yield_rate=.75, gain=.1,
                normals=[1,-1])
    if fine:
        card["frequency"] = 5
    return card


def grow(card):
    if (type(card) is not dict or "parent" not in card or card != write(card["parent"], "frequency" in card)
            or type(card.get("frequency",1)) is not int
            or any(type(x) is not int for x in card["normals"]+
                   [card["contacts"],card["founder"],card["fingers"]])):
        raise ValueError("Invalid oriented recipe")
    board = horizon.grow(card["parent"])
    board["seam"] = {k:v for k,v in card.items() if k != "parent"}
    return board
