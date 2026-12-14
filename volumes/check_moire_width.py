"""Audit the saved detector with continuous intervals and Python integer sums."""
import json
from pathlib import Path

report = json.loads((Path(__file__).parent / "results/moire_width.json").read_text())
size = 64*65*16


def intervals(cycles, phase, width):
    step = size // cycles // 16
    for i in range(cycles+1):
        start = (16*i - phase)*step
        yield max(0, start), min(size, start + width*step)


def overlap(a, b, width):
    bins = [0]*16
    for lo, hi in intervals(64, a, width):
        for start, end in intervals(65, b, width):
            left, right = max(lo, start), min(hi, end)
            while left < right:
                index = left // 4160
                edge = min(right, (index+1)*4160)
                bins[index] += edge-left
                left = edge
    return bins


for width, record in report.items():
    field = [overlap(*divmod(i, 16), int(width)) for i in range(256)]
    assert all(field[int(i)] == v for i, v in record["examples"].items())
    for row in record["rows"]:
        detector = row["overlap"]
        accepted = {"single": {15, 0, 1}, "double": {15, 0, 1, 7, 8, 9},
                    "shift": {1, 2, 3, 9, 10, 11}}[row["task"]]
        errors = [0]*16
        for i, bins in enumerate(field):
            if i in row["train"]:
                continue
            offset = (i%16 - i//16)%16
            light = sum(x*y for x, y in zip(bins, detector["mask"]))
            decision = detector["scale"]*light > detector["threshold"]
            errors[offset] += decision != (offset in accepted)
        assert sum(errors) == detector["errors"]
        print(width, row["seed"], row["task"], errors)
