"""Shared ring at the midpoint of the two temporal trees."""
from . import fractal_t1


def write(parent):
    return dict(format="t1-overlap-v1",parent=parent,orders=[1,2,4],sites=128,
                material="tanh",scale=.05)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(n) is not int for n in card["orders"]+[card["sites"]])):
        raise ValueError("Invalid overlap recipe")
    board=fractal_t1.grow(card["parent"])
    board["overlap"]={k:v for k,v in card.items() if k!="parent"}
    return board
