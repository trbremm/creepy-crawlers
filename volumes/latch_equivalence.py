"""Explore the binary latch example after scheduling. Run with python -S -m volumes.latch_equivalence."""

from collections import Counter, deque
from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from .engine import Compiler, Runner
from .memory_classes import transition


ALPHABET = tuple(product(map(Fraction, (0, 1)), (False, True), map(Fraction, (0, 1))))


def project(state):
    """Only the latch's pending pulse and feedback have one-tick delays."""
    return tuple(queue for queue in state if len(queue) == 1)


def compare(original, candidate, *, check_projection=False):
    names = ("write", "reset", "extra")
    left, right = transition(original, names), transition(candidate, names)
    start = (left[0], right[0])
    seen = {start}
    pending = deque([(start, ())])
    live = {}
    held_only = {}
    collision = None
    levels = Counter()
    while pending:
        pair, prefix = pending.popleft()
        levels[len(prefix)] += 1
        for row in ALPHABET:
            path = prefix + (row,)
            a, x = left[1](pair[0], row)
            b, y = right[1](pair[1], row)
            if x != y:
                return [(int(w), r, int(e)) for w, r, e in path], x, y
            # Cross-check each representative edge from cold start on both ring buffers.
            for program, slots in ((original, left[2]), (candidate, right[2])):
                runner = Runner.from_program(program)
                for event in path:
                    actual = runner.step(zip(slots, event))
                if tuple(actual) != x:
                    raise AssertionError((path, actual, x))
            if check_projection:
                key = project(pair[0]), row
                result = project(a), x
                if project(a) != b or live.setdefault(key, result) != result:
                    raise AssertionError("Live history lost a distinction")
                # The last one-tick queue is the latch feedback in this schedule.
                prior, old_path = held_only.setdefault((key[0][-1], row), (x, path))
                if prior != x and collision is None:
                    collision = old_path, path
            if (a, b) not in seen:
                seen.add((a, b))
                pending.append(((a, b), path))
    print(f"{len(seen)} pairs, {len(seen)*len(ALPHABET)} edges, {len(live)} live edges")
    print("New pairs by shortest prefix length", dict(levels))
    if check_projection:
        if collision is None:
            raise AssertionError("Expected held alone to lose the pending pulse")
        print("held alone loses", [[(int(w), r, int(e)) for w, r, e in p] for p in collision])
    return None


def main():
    spec = json.loads(Path(__file__).with_name("examples").joinpath("latch.json").read_text())
    full = Compiler(spec).build()
    cut = Compiler(spec).build(prune_dead=True)
    mismatch = compare(full, cut, check_projection=True)
    if mismatch:
        raise AssertionError(mismatch)
    for field, value in (("delay", 0), ("initial", True)):
        changed = deepcopy(spec)
        link = changed["modules"]["bench"]["nodes"]["state"]["inputs"]["set"]
        link[field] = value
        if not link["delay"]:
            del link["initial"]
        witness = compare(full, Compiler(changed).build(prune_dead=True))
        if not witness:
            raise AssertionError(field)
        print(field, value, witness)


if __name__ == "__main__":
    main()
