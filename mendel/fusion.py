"""Pair already grown Voice organs without renumbering their internal springs."""
import json
from . import voice


def write():
    return dict(format="fusion-1", leaf=voice.write("spark"), sizes=[1, 2, 4],
                seam="whole-face", clock=1)


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(write(), sort_keys=True):
        raise ValueError("Invalid fusion genome")
    base = voice.grow(card["leaf"])["voice"]
    edges = [[a, b, axial, 0] for a, b, axial, _ in base["edges"]]
    stages = []
    for n in card["sizes"]:
        if n > 1:
            offset = 175 * (n // 2)
            right = [[a+offset, b+offset, z, tag+n//2 if tag else 0]
                     for a, b, z, tag in edges]
            edges = edges + right + [[offset-25+i, offset+i, 1, n//2] for i in range(25)]
        stages.append(dict(base, shape=[5, 5, 7*n], edges=edges, substeps=card["clock"],
                           boundary=list(range(0, 8, 4//n))))
    return stages
