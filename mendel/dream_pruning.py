"""Closed variant of the question-pruning recipe."""
from . import question_pruning


def write(parent):
    return dict(format="dream-contact-v1", parent=parent, coupling="angular-neighbours",
                interference="product", usage="selection")


def grow(card):
    if type(card) is not dict or "parent" not in card or card != write(card["parent"]):
        raise ValueError("Invalid dream recipe")
    board = question_pruning.grow(card["parent"])
    board["quiet"]["dream"] = {k:v for k,v in card.items() if k!="parent"}
    return board

# Separate closed extension for the exploratory sensory-shift comparison.
def shifts(parent):
    return dict(format="sensory-shift-v1",parent=parent,step=1.0)


def grow_shifts(card):
    if type(card) is not dict or "parent" not in card or card!=shifts(card["parent"]):
        raise ValueError("Invalid sensory shift")
    board = grow(card["parent"])
    board["quiet"]["shift_step"] = card["step"]
    return board
