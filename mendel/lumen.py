"""Frozen extension of the Spark II.1 developmental card."""
import json
from . import spark_ii1


def write(wide=False):
    return dict(format="lumen-v1", parent=spark_ii1.write(),
                recoil=dict(retention=.72, spread=.14, strength=4.0 if wide else 20.0, quiet=True),
                field=dict(persistence=.78, exploration=5.6) if wide else {})


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) not in [json.dumps(write(w), sort_keys=True) for w in (False, True)]:
        raise ValueError("Invalid Lumen genome")
    board = spark_ii1.grow(card["parent"])
    board["inquiry"].update(card["field"])
    return dict(board, recoil=card["recoil"].copy())
