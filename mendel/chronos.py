"""Chronos 1. Embed the new distal tissue in Fusion's existing four-part ring."""
import json
from . import fusion


def write():
    return dict(format="chronos-1", parent=fusion.write("ring"), pupil=dict(
        scale=1000, landmark=4.4, ridge=.00001, forecastDepth=8,
        span=16, rates=[1., .25, .0625], threshold=.55, rest=.975,
        pressure=.16, leak=.05, target=.025, floor=.65, ceiling=1.35,
        periods=[6,12,24], retention=[.8,.9,.95], coupling=.06,
        weak=.35, coherence=.9))


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid Chronos genome")
    mesh=fusion.grow(card["parent"])[-1]
    return dict(mesh=mesh, sites=[675+x for x in mesh["inputs"]], pupil=card["pupil"])
