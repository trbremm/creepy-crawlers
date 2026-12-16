"""A two-sided deformation of an established T1 transition sheet."""
from . import self_rehearsal


def write(parent):
    return dict(format="opposed-rehearsal-v1",parent=parent,normals=[1,-1],
                join="saturating-overlap",power=4,half_rate=.5)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["power"]) is not int or any(type(n) is not int for n in card["normals"])):
        raise ValueError("Invalid oriented rehearsal recipe")
    board=self_rehearsal.grow(card["parent"])
    board["opposed"]={k:v for k,v in card.items() if k!="parent"}
    return board
