"""Validated second-generation Spark. The genome contains no episode or action."""
import json
from . import spark_scale


def write():
    return dict(format="spark-adaptive-v1", parent=spark_scale.write(64),
                recall=dict(ends=[4,16,64], retention=.98, inverseTemp=4,
                            history=64, budget=8, consolidation=.5),
                muscle=dict(rate=.16, spread=.12, gain=1.6))


def grow(card):
    key=lambda x:json.dumps(x,sort_keys=True,allow_nan=False)
    if key(card)!=key(write()):
        raise ValueError("Invalid adaptive Spark genome")
    board=spark_scale.grow(card["parent"])
    board.update(recall=card["recall"].copy(),muscle=card["muscle"].copy())
    return board
