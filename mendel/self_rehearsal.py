"""Enable the existing transition plasticity on internally generated contact fields."""
from . import recall_chain


def write(parent):
    return dict(format="self-rehearsal-v1", parent=parent, target="generated-contact-field")


def grow(card):
    if (type(card) is not dict or "parent" not in card or card!=write(card["parent"])
            or card["parent"].get("port")!="joint"):
        raise ValueError("Invalid self-rehearsal recipe")
    board=recall_chain.grow(card["parent"])
    board["self_rehearsal"]=card["target"]
    return board
