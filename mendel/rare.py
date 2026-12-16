"""A closed extension of the sleep board. No terrain or policy labels in the genome."""
from . import sleep


def write(parent):
    return dict(format="omission-v1",parent=parent,width=.032,step=.16,threshold=.2)


def grow(card):
    if type(card) is not dict or "parent" not in card or card!=write(card["parent"]):
        raise ValueError("Invalid omission recipe")
    board = sleep.grow(card["parent"])
    board["omission"] = {k:v for k,v in card.items() if k!="parent"}
    return board
