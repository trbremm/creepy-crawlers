"""Fixed crosses. Only motion-map genes are inherited from Atlas."""
import json
from . import voice, aster_atlas


def write(name):
    return dict(format="partner-atlas-v1", parent=voice.write(name), donor=aster_atlas.write())


def grow(card):
    key = lambda v: json.dumps(v, sort_keys=True, allow_nan=False)
    if key(card) not in [key(write(k)) for k in ("spark", "yang")]:
        raise ValueError("Invalid partner atlas")
    board = voice.grow(card["parent"])
    donor = aster_atlas.grow(card["donor"])
    if board["bonds"] != donor["bonds"] or board["geometry"] != donor["geometry"]:
        raise ValueError("Incompatible atlas geometry")
    for field in ("atlas", "receptors"):
        board[field] = donor[field]
    return board
