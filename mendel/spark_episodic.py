"""Mendel extension for bounded lifetime replay on adaptive Spark."""
from . import spark_adaptive


def write():
    return dict(format="spark-episodic-v1", parent=spark_adaptive.write(),
                archive=dict(blocks=128, context=3))


def grow(card):
    if card != write():
        raise ValueError("Invalid episodic genome")
    board = spark_adaptive.grow(card["parent"])
    return dict(board, archive=card["archive"].copy())
