"""An oriented motor port on a Voice leaf next to the active body."""
import json
from . import synchrony, fusion


def write():
    return dict(format="inquiry-1",parent=synchrony.write(),reverse=.2,
                crossing=.19,retention=.96,deadline=18,echo=.5)


def grow(card):
    if json.dumps(card,sort_keys=True,allow_nan=False)!=json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid inquiry genome")
    leaf=fusion.grow(fusion.write("ring"))[0]
    return dict(synchrony.grow(card['parent']),leaf=leaf,inquiry=card)
