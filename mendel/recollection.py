"""Add two opposed afferents to a second copy of the original sheet."""
from . import stem_echo


def write(parent):
    return dict(format="t1-recollection-v1", parent=parent, normals=[1,-1],
                join="write-and-read", update="incident-face-only")


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or any(type(n) is not int for n in card["normals"])):
        raise ValueError("Invalid recollection recipe")
    board=stem_echo.grow(card["parent"])
    board["observer"]={k:v for k,v in card.items() if k!="parent"}
    return board
