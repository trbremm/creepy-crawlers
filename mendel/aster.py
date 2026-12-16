"""A fixed T1 cross between the full cloud and an oriented residual memory."""
import json
from . import hypercloud


STRENGTHS = (.4, .8, 1.6, 3.2, 6.4)


def write(compliance=1.6):
    founder = hypercloud.write()
    founder["material"]["restoring"] = 2.4
    return dict(format="frankenbolt-aster-v1", founder=founder,
                junction=dict(order=2, tau=.21, fast=.35, slow=3., rate=.35,
                              compliance=compliance, normals=[1, -1]))


def grow(card):
    def canonical(value):
        return json.dumps(value, sort_keys=True, allow_nan=False)
    if canonical(card) not in {canonical(write(c)) for c in STRENGTHS}:
        raise ValueError("Invalid Aster genome")
    board = hypercloud.grow(card["founder"])
    board["aster"] = card["junction"].copy()
    return board
