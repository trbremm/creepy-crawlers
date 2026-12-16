"""Reciprocal contacts between the recall face and the source tissue."""
from . import recollection


def write(parent):
    return dict(format="t1-reciprocal-v1",parent=parent,port="retrieval-face",
                scale=1e-6, join="transpose", launch="rest")


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["scale"]) is not float):
        raise ValueError("Invalid reciprocal recipe")
    board=recollection.grow(card["parent"])
    board["reciprocal"]={k:v for k,v in card.items() if k!="parent"}
    return board
