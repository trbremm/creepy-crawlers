"""Second, explicitly exploratory architecture with a distal receptor."""
import json
from . import aster_turtles


def write():
    reader = aster_turtles.write()["reader"]
    reader.update(distal=True,conflict=.001,coupling=1.6)
    return dict(format="aster-turtles-port-v1",reader=reader,parent=aster_turtles.write())


def grow(card):
    def canonical(v):
        return json.dumps(v, sort_keys=True, allow_nan=False)
    if canonical(card) != canonical(write()):
        raise ValueError("Invalid distal reader")
    board = aster_turtles.grow(card["parent"])
    board["reader"] = card["reader"].copy()
    return board
