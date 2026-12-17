"""What can one complete snapshot reveal, with a known clock and one nonzero erasure?"""
from collections import Counter
import numpy as np
from .highlife_address import board, cases, step


def timeline():
    rows = list(cases())
    assert len(rows) == 720
    cells = np.stack([board(damaged) for _, damaged, _, _ in rows])
    previous = {}
    for tick in range(97):
        snapshots = [x.tobytes() for x in np.packbits(cells.reshape(len(rows), -1), axis=1)]
        for label in ("board", "value", "site"):
            groups = {}
            for snap, (prior, _, _, site) in zip(snapshots, rows):
                tag = {"board": None, "value": prior[site], "site": site}[label]
                groups.setdefault((snap, tag), Counter())[tuple(prior)] += 1
            certain = sum(sum(c.values()) for c in groups.values() if len(c) == 1)
            best = sum(max(c.values()) for c in groups.values())
            assert certain <= previous.get(label, (720, 720))[0]
            assert best <= previous.get(label, (720, 720))[1]
            if (certain, best) != previous.get(label):
                yield tick, label, certain, best
            previous[label] = certain, best
        if tick < 96:
            cells = step(cells)
    assert previous == {"board": (0, 255), "value": (630, 675), "site": (720, 720)}


if __name__ == "__main__":
    print("tick observation certain best")
    for row in timeline():
        print(*row)
