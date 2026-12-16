"""A closed developmental extension of the two-surface contact board."""
from . import oriented


def write(parent):
    return dict(format="sleep-strip-v1", parent=parent, capacity=40,
                match=.94, decay=.025, floor=.004, replay=.42, trim=.25)


def grow(card):
    if type(card) is not dict or "parent" not in card or card!=write(card["parent"]):
        raise ValueError("Invalid contact development recipe")
    if type(card["capacity"]) is not int:
        raise ValueError("Invalid capacity")
    board = oriented.grow(card["parent"])
    board["plastic"] = {k:v for k,v in card.items() if k!="parent"}
    return board
