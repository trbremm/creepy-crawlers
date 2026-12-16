"""An offline explorer grown from the same oriented substrate as the memory job."""
from . import oriented


def recipe(parent):
    return dict(parent=parent,format="horizon-imagine-1",gain=.35,retention=1.0,
                passes=4,material_scale=1.4,operation_radius=1.5,capability_scale=.65)


def grow(card):
    if (type(card) is not dict or "parent" not in card or
            card!=recipe(card["parent"]) or type(card["passes"]) is not int):
        raise ValueError("Invalid explorer recipe")
    board = oriented.grow(card["parent"])
    board["seam"].update(frequency=1,retention=card["retention"],yield_rate=card["gain"])
    board["explorer"] = {k:v for k,v in card.items() if k!="parent"}
    return board
