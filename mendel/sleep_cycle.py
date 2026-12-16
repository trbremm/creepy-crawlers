"""Closed variant of the oriented genome for the quiet interval experiment."""
from . import oriented


def write(parent):
    return dict(format="quiet-contact-v1", parent=parent, steps=48, keep=768,
                retention=.999, rehearsal=.5)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(card[k]) is not int for k in ("steps","keep"))):
        raise ValueError("Invalid quiet-contact recipe")
    board = oriented.grow(card["parent"])
    board["quiet"] = {k:v for k,v in card.items() if k!="parent"}
    return board
