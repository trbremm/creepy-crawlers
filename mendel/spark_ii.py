"""Spark II grows a local place x direction volume on episodic Spark."""
import json
from . import spark_episodic


def write():
    return dict(format="spark-II-v1", parent=spark_episodic.write(),
                inquiry=dict(side=41, spacing=.016, directions=12, calibration=.055,
                             units=[6., .2], adaptation=.22, spread=.14,
                             persistence=.62, resistance=32., exploration=2.8,
                             attraction=2., decay=.96))


def grow(card):
    key = lambda c: json.dumps(c, allow_nan=False, sort_keys=True)
    if key(card) != key(write()):
        raise ValueError("Invalid Spark II genome")
    return dict(spark_episodic.grow(card["parent"]), inquiry=card["inquiry"].copy())
