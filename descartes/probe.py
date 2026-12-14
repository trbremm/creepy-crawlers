"""Run python -m descartes.probe [private_word recorded_word] from the lab root."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

from volumes.engine import Compiler, Runner, prepare

spec = Path(__file__).resolve().parents[1] / "volumes/examples/latch.json"
program = Compiler(json.loads(spec.read_text())).build()
width, depth, steps, _, outputs = prepare(program, [])
slots = [program["inputs"][k][0] for k in ("write", "reset", "extra")]
events = {c: list(zip(slots, (Fraction(c in "WB"), c in "RB", Fraction(0))))
          for c in "HWRB"}


def trace(word):
    board = Runner(width, depth, steps, outputs)
    return "".join(str(int(board.step(events[c])[0])) for c in word)


def predict(word):
    # Independent model of next available bit, including any pending set.
    bit = False
    result = ""
    for c in word:
        visible = bit and c not in "RB"
        result += str(int(visible))
        bit = visible or c in "WB"
    return result


def locate(expected, left, right):
    if left == right == expected:
        return "unknown"
    if expected == left:
        return "left"
    if expected == right:
        return "right"
    return "neither"


def count(hist):
    # Each live word in a bucket ties with every recording in that bucket.
    total = sum(hist.values()) ** 2
    ties = sum(n*n for n in hist.values())
    for x in hist:
        assert locate(x, x, x) == "unknown"
        for y in hist:
            if x != y:
                assert locate(x, x, y) == "left"
                assert locate(x, y, x) == "right"
    return dict(traces=len(hist), pairs=total, ties=ties,
                tie_rate=str(Fraction(ties, total)),
                uniform_trace_tie_rate=str(Fraction(1, len(hist))),
                most_common=hist.most_common(1)[0])


def sweep(menu, ticks):
    raw, readback = Counter(), Counter()
    for word in product(menu, repeat=ticks):
        extended = word + ("H",)
        actual = trace(extended)
        assert actual == predict(extended), (word, actual)
        raw[actual[:-1]] += 1
        readback[actual] += 1
    return dict(commands=ticks, immediate=count(raw), extra_hold=count(readback))


def demo(private, recorded):
    if len(private) != len(recorded) or not private or set(private+recorded) - events.keys():
        sys.exit("Use two equal-length words over H W R B.")
    for suffix in ("", "H"):
        a, b = private + suffix, recorded + suffix
        x, y = trace(a), trace(b)
        print(a, x, "|", b, y, "| live", locate(predict(a), x, y),
              "| swapped", locate(predict(a), y, x))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        demo(*sys.argv[1:])
    else:
        print(json.dumps({m: [sweep(m, t) for t in range(1, 9)]
                          for m in ("HWR", "HWRB")}, indent=2))
