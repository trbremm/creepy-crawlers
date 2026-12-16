"""Mendel develops a recurrent join on the earlier crossing organ."""
from . import crossing


def write(parent):
    return dict(format="recursive-crossing-v1",parent=parent,rounds=8,share=.5)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["rounds"]) is not int):
        raise ValueError("Invalid recurrent crossing")
    return dict(crossing.grow(card["parent"]),rounds=card["rounds"],share=card["share"])
