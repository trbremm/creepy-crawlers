"""Temporary surprise response around the existing omission board."""
from . import rare


def write(parent):
    return dict(format="exception-v1", parent=parent, threshold=.8, lifetime=128,
                confidence=.5, sharpness=8, tag_heat=.01)


def grow(card):
    if not isinstance(card, dict) or "parent" not in card or card != write(card["parent"]):
        raise ValueError("Invalid surprise response")
    board = rare.grow(card["parent"])
    board["exception"] = {k:v for k,v in card.items() if k != "parent"}
    return board
