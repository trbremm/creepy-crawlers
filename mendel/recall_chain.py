"""Three matched ways to connect a retrieval to a later contact pattern."""
from . import reciprocal

PORTS=("content","contacts","joint")


def write(parent,port):
    return dict(format="recall-chain-v1",parent=parent,port=port,stride=8,rate=.75,
                floor=1e-12,join="one-step-trace")


def grow(card):
    if (type(card) is not dict or "parent" not in card or card.get("port") not in PORTS
            or card!=write(card["parent"],card["port"]) or type(card["stride"]) is not int):
        raise ValueError("Invalid retrieval join")
    board=reciprocal.grow(card["parent"])
    board["chain"]={k:v for k,v in card.items() if k!="parent"}
    return board
