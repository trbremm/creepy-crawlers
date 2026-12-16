"""An offline explorer with fading pressure and a second-write rule."""
from . import horizon_imagine


def recipe(parent):
    return dict(format="horizon-consolidation-1",parent=parent,half_life=3,lifetime=9)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=recipe(card["parent"])
            or any(type(card[k]) is not int for k in ("half_life","lifetime"))):
        raise ValueError("Invalid consolidation recipe")
    board = horizon_imagine.grow(card["parent"])
    board["consolidation"] = {k:v for k,v in card.items() if k!="parent"}
    return board
