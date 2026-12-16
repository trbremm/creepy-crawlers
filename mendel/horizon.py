"""Develop the temporal forks and their shared, deformable sensory surface."""
from . import harmonics


def write(parent):
    return dict(format="horizon-present-v1", parent=parent, spans=[4, 8, 12],
                decay=[.5, .75, .875, .9375], yield_rate=.08, gain=.25,
                orders=[1, 2, 4], exponent=1)


def grow(card):
    if (type(card) is not dict or "parent" not in card or card != write(card["parent"])
            or any(type(n) is not int for n in card["spans"]+card["orders"]+[card["exponent"]])):
        raise ValueError("Invalid Horizon recipe")
    board = harmonics.grow(card["parent"])
    cfg = board["horizon"] = {k:v for k,v in card.items() if k != "parent"}
    assert cfg["orders"] == board["overlap"]["orders"]
    assert sum(cfg["spans"])+1 == board["rollout"]["steps"]

    def develop(node, level):
        if level:
            node["span"] = cfg["spans"][level-1]
        for child in node["children"]:
            develop(child, level+1)
    develop(board["fractal"]["root"], 0)
    return board
