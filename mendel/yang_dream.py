"""A bounded motion replay organ for the existing Yang lineage."""
import json
from . import partner_thump


def write():
    return dict(format="yang-dream-v1", parent=partner_thump.write("yang"),
                sleep=dict(capacity=64, budget=8))


def grow(card):
    def key(x):
        return json.dumps(x, sort_keys=True, allow_nan=False)
    if key(card) != key(write()):
        raise ValueError("Invalid Yang dream genome")
    board = partner_thump.grow(card["parent"])
    board["sleep"] = dict(card["sleep"])
    return board
