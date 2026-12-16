"""Two learned neighbourhoods can each supply either coordinate."""
from . import neighbours


def write(parent):
    return dict(format="neighbour-crossing-v1",parent=parent,prefix=5,orders=["material","structure"])


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["prefix"]) is not int):
        raise ValueError("Invalid crossing")
    return neighbours.grow(card["parent"])
