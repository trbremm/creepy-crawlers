"""Pair already grown Voice organs without renumbering their internal springs."""
import json
from . import voice


def write(face="square"):
    if face not in ("square", "ring"):
        raise ValueError("Unknown face")
    return dict(format="fusion-1", leaf=voice.write("spark"), sizes=[1, 2, 4],
                seam="whole-face", clock=1, face=face)


def grow(card):
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(write(card["face"]), sort_keys=True):
        raise ValueError("Invalid fusion genome")
    base = voice.grow(card["leaf"])["voice"]
    edges = [[a, b, axial, 0] for a, b, axial, _ in base["edges"]]
    if card["face"] == "ring":
        # Same 25 sites and 40 lateral springs. Three radii, eight spokes.
        spokes = [i for i in range(25) if i not in base["inputs"] and i != 12]
        inner, middle, rim = spokes[:8], spokes[8:], base["inputs"]
        edges = [e for e in edges if e[2]]
        for z in range(0, 175, 25):
            for k in range(8):
                j = (k+1) % 8
                edges.extend([z+a, z+b, 0, 0] for a, b in (
                    (12, inner[k]), (inner[k], middle[k]), (middle[k], rim[k]),
                    (inner[k], inner[j]), (middle[k], middle[j])))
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
