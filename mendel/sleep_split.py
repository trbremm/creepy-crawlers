"""A closed extension of the delayed experience register."""
from . import disagreement


def write(parent):
    return dict(format="opposing-traces-v1", parent=parent, minimum=3,
                prior=2., channel="pressure", rule="opposing-centroids")


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or type(card["minimum"]) is not int):
        raise ValueError("Invalid competition recipe")
    board = disagreement.grow(card["parent"])
    board["quiet"]["competition"] = {k:v for k,v in card.items() if k!="parent"}
    return board


def contest(parent):
    return dict(format="sleep-channel-contest-v1", parent=parent, folds=3,
                required_wins=2, improvement=.10)


def develop(card):
    if (type(card) is not dict or "parent" not in card or card!=contest(card["parent"])
            or any(type(card[k]) is not int for k in ("folds","required_wins"))):
        raise ValueError("Invalid contest")
    board = grow(card["parent"])
    board["quiet"]["competition"].update({k:card[k] for k in
                                          ("folds","required_wins","improvement")})
    return board
