"""Synthetic return probes for the frozen two-address Ouroboros school."""

from itertools import product
import json
from pathlib import Path
from random import Random


_TABLE = Path(__file__).resolve().parents[1] / "ouroboros" / "return-seams.json"


def cases(depth):
    """Enumerate all initial pairs and sequences of (target, value) edits.

    The first observation is the initial pair. Later observations pack
    the resulting pair above the target bit. Answers are examiner-only
    triples of prior bits and target, newest edit first.
    """
    if type(depth) is not int or depth < 0:
        raise ValueError("depth must be a nonnegative integer")
    write = json.loads(_TABLE.read_bytes())["write"]
    rows = []
    for start, *edits in product(range(4), repeat=depth + 1):
        state = start
        bits = [start >> 1, start & 1]
        observations = [start]
        answers = []
        for edit in edits:
            target, value = divmod(edit, 2)
            answers.append([*bits, target])
            bits[target] = value
            state = write[state][edit]
            if state != 2 * bits[0] + bits[1]:
                raise ValueError("frozen write table disagrees with bit assignment")
            observations.append(2 * state + target)
        rows.append(dict(start=start, edits=edits, observations=observations,
                         answers=answers[::-1]))
    return rows


def partition(seed):
    """Return 48 training and 16 held-out depth-two trials.

    Per starting pair, withhold one example for each combination of
    changing and unchanged writes. Use each ordered target pair once
    across those four examples. Only the examiner uses these strata.
    """
    rng = Random(seed)
    held = set()
    for start in range(4):
        targets = list(product(range(2), repeat=2))
        rng.shuffle(targets)
        for changes, pair in zip(product(range(2), repeat=2), targets):
            bits = [start >> 1, start & 1]
            edits = []
            for target, change in zip(pair, changes):
                bits[target] ^= change
                edits.append(2 * target + bits[target])
            held.add((start, *edits))
    train, test = [], []
    for row in cases(2):
        group = test if (row["start"], *row["edits"]) in held else train
        group.append(row)
    rng.shuffle(train)
    rng.shuffle(test)
    return train, test
