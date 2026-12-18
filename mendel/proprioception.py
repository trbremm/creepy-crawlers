"""One additional eight-contact measurement, unchanged Voice motion."""
import json
from . import reafference


def write():
    return dict(format="proprioception-1", parent=reafference.write(), gain=.73)


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False)!=json.dumps(write(),sort_keys=True):
        raise ValueError("Invalid proprioception genome")
    return dict(reafference.grow(card['parent']),gain=card['gain'])
