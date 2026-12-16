"""T1 imagination with a frozen hyperbolic gate and moving hinges."""
from pathlib import Path
import json
from . import imagination

WEIGHTS=Path(__file__).resolve().parents[1]/"ribbon/tree/results/router_mixed_reach_20261211.json"


def write(parent):
    return dict(format="t1-forecast-tree-v1",parent=parent,depth=7,copies=2,load=.09,
                period=25,readout="leaf-ring",checkpoint="hyp:1",placement=5201)


def grow(card):
    if type(card) is not dict or "parent" not in card or card!=write(card["parent"]):
        raise ValueError("Invalid tree genome")
    board=imagination.grow(card["parent"])
    board["tree"]={k:v for k,v in card.items() if k!="parent"}
    board["tree"]["weights"]=json.loads(WEIGHTS.read_bytes())["weights"][card["checkpoint"]]
    return board
