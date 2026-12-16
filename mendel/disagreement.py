"""An episode register and a fixed disagreement measure for sleep."""
from . import dream_pruning


def write(parent):
    return dict(format="disputed-contact-v1",parent=parent,capacity=288,
                measure="opposed-residual",reach=.5,questions=48)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(card[k]) is not int for k in ("capacity","questions"))):
        raise ValueError("Invalid disputed contact recipe")
    board = dream_pruning.grow(card["parent"])
    board["quiet"]["dispute"] = {k:v for k,v in card.items() if k!="parent"}
    return board
