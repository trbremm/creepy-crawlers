"""A second, short-lived place field beside Lumen's persistent map."""
import json
from . import lumen_release


def write():
    return dict(format="aurora-v1", parent=lumen_release.write(),
                trail=dict(retention=.978, uptake=.35, coupling=1.65, spread=.14))


def grow(card):
    key = lambda v: json.dumps(v, allow_nan=False, sort_keys=True)
    if key(card) != key(write()):
        raise ValueError("Invalid Aurora genome")
    return dict(lumen_release.grow(card["parent"]), trail=card["trail"].copy())
