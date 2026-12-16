"""Place the two spectra on the existing feedback contacts."""
from . import harmonics


def write(parent):
    return dict(format="t1-stem-modes-v1",parent=parent,join="stem-feedback",contacts=16)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["contacts"]) is not int):
        raise ValueError("Invalid stem recipe")
    board=harmonics.grow(card["parent"])
    w=board["volume"]["part"]["weights"]
    if sum(bool(f and any(v)) for f,v in zip(w["isf"],w["fb"]))!=card["contacts"]:
        raise ValueError("Missing feedback contacts")
    board["stem_modes"]={k:v for k,v in card.items() if k!="parent"}
    return board
