"""Mendel develops ten concurrent sheets, one for every starting pair."""
from . import recursive_cross


def write(parent,spread=False):
    card=dict(format="simmering-grids-v1",parent=parent,ticks=64,period=8,
                stiffness=[.08,.14,.22],drag=.075,coupling=.19,yield_point=.30,
                rate=.04,limit=.35,feedback=.35)
    if spread:
        card["spread"]=.025
    return card


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"],"spread" in card)
            or type(card["period"]) is not int or type(card["ticks"]) is not int):
        raise ValueError("Invalid simmering recipe")
    board=recursive_cross.grow(card["parent"])
    board["simmer"]={k:v for k,v in card.items() if k!="parent"}
    if "spread" in card:
        board["simmer"]["shape"]=board["shape"]
    assert board["rounds"]*card["period"]==card["ticks"]
    return board
