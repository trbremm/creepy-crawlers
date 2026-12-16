"""An inherited quiet rule. No environment labels enter the recipe."""
from . import sleep_cycle


def write(parent):
    return dict(format="question-pruning-v1", parent=parent, rule="least-answer-change")


def grow(card):
    if type(card) is not dict or "parent" not in card or card != write(card["parent"]):
        raise ValueError("Invalid question recipe")
    board = sleep_cycle.grow(card["parent"])
    board["quiet"]["selector"] = card["rule"]
    return board
