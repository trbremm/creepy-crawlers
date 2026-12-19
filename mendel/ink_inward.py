"""Mendel card for a bilateral extension to each Quill port."""
import json
from .quill import genome


def write():
    return dict(format="quill-inward-1", parent=genome(), interval=12, budget=12,
                leak=.62, gain=.72, motor=.32, spread=.14, decay=.96)


def emit(card):
    payload = json.dumps(card, sort_keys=True, allow_nan=False)
    if payload != json.dumps(write(), sort_keys=True):
        raise ValueError("Unvalidated inward wiring")
    return "window.INWARD_GENOME = " + payload + ";\n"


def arms(small=False):
    """Keep the 144-tick growth window across eight simultaneously active lobes."""
    return dict(write(), interval=12 if small else 4, budget=12 if small else 36, parent=dict(ports={str(i):1 for i in range(8)}))
