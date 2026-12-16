"""Acceleration-only offspring of the earlier octet wiring panel."""
from . import lobes


def grow(card):
    board=lobes.grow(card)
    board["format"]="inertial-octet-v1"
    board["volume"]["body"]["receptors"]=["acceleration"]
    board["routes"]={k:["estimate" if x=="velocity" else x for x in v]
                     for k,v in board["routes"].items()}
    board["integration"]=dict(kind="signed-conserved-field-v1",dt=.02,initial="rest")
    return board
