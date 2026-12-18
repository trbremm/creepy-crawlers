"""Opt-in developmental extension for a copy of the #280 volume."""
from . import genesis, cajal


def write(parent):
    return dict(format="genesis-sleep-v1", parent=parent, tonic=.25)


def grow(card):
    gene=write(card["parent"])
    if cajal.canonical(card)!=cajal.canonical(gene):
        raise ValueError("Invalid sleep card")
    return dict(mesh=genesis.grow(gene["parent"]), tonic=gene["tonic"])
