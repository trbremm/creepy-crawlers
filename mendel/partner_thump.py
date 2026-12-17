"""Validated additive ear for the two Atlas founders."""
import json
from . import partner_atlas


def write(name):
    return dict(format="partner-thump-v1", parent=partner_atlas.write(name),
                thump=dict(field="tapear-hard", points=16, seed=716, tail=1.4,
                           retention=.96, support=8, dominance=.80, width=4., coupling=1., contact=[1,1,1]))


def grow(card):
    def key(x):
        return json.dumps(x, sort_keys=True, allow_nan=False)
    if key(card) not in [key(write(n)) for n in ("spark", "yang")]:
        raise ValueError("Invalid thump genome")
    board = partner_atlas.grow(card["parent"])
    nx, ny, nz = board["voice"]["shape"]
    x, y, z = card["thump"]["contact"]
    if not (0 <= x < nx and 0 <= y < ny and 0 <= z < nz):
        raise ValueError("Missing voice contact")
    board["thump"] = dict(card["thump"], site=x+nx*(y+ny*z))
    return board
