"""Extend the one-step phenotype without changing the learned contacts."""
from . import extrapolator


def write(parent):
    return dict(format="octet-rollout-v1",parent=parent,steps=25,
                reafference="predicted-acceleration",plasticity="experience-only")


def grow(card):
    if type(card) is not dict or "parent" not in card or card!=write(card["parent"]) or type(card["steps"]) is not int:
        raise ValueError("Invalid rollout genome")
    board=extrapolator.grow(card["parent"])
    board["rollout"]={k:v for k,v in card.items() if k!="parent"}
    return board
