"""Graft the broad oriented seam onto the validated harmonic stem."""
from . import oriented,stem_modes


def write(parent,seam):
    return dict(format="t1-stem-echo-v1",parent=parent,seam=seam,join="opposed-roots")


def grow(card):
    if (type(card) is not dict or "parent" not in card or "seam" not in card
            or card!=write(card["parent"],card["seam"])):
        raise ValueError("Invalid stem echo recipe")
    board=stem_modes.grow(card["parent"])
    donor=oriented.grow(card["seam"])
    if donor["volume"]!=board["volume"] or card["seam"]!=oriented.write(card["seam"]["parent"]):
        raise ValueError("Expected matched broad tissue")
    board["seam"]=donor["seam"]
    board["echo"]=card["join"]
    return board
