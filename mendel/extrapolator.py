"""Mendel's experimental offspring of the acceleration-only octet board."""
from . import inertial_lobes


def write(parent):
    return dict(format="octet-forecast-v1", parent=parent, ports=["estimate","acceleration"],
                stem="fly_field_adder", predictor="local-vector-delta-v1",
                feedback=.12, rate=.18, horizon_ticks=1)


def grow(card):
    if type(card) is not dict or "parent" not in card or card!=write(card["parent"]):
        raise ValueError("Unexpected extrapolator recipe")
    board=inertial_lobes.grow(card["parent"])
    board.pop("routes")
    board.update({k:v for k,v in card.items() if k!="parent"})
    return board
