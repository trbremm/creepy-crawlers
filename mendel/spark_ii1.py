"""Mendel blueprint for the Spark II.1 sensor and map extension."""
import json
from . import spark_ii


def write():
    return dict(format="spark-II.1-v1", parent=spark_ii.write(),
                alignment=dict(exposure=.04, contrast=.18, tau=.21,
                               noise=.012, variation=.035, margin=4., contact=.004, force=.015, repeats=2,
                               radius=.048, pull=.7, horizon=512, sleepWeight=4.))


def grow(card):
    key = lambda x: json.dumps(x, sort_keys=True, allow_nan=False)
    if key(card) != key(write()):
        raise ValueError("Invalid Spark II.1 genome")
    return dict(spark_ii.grow(card["parent"]), alignment=card["alignment"].copy())
