"""Classical moving fields. Run from the repository root with Python 3.10+."""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import product

if __package__:
    from .space_time_loop import N, move
else:
    from space_time_loop import N, move

WAVE = "01234321"
PHASES = range(N)


@cache
def shift(field, amount):
    return move(field, (0, amount))


@cache
def gap(a, b):
    """Align the whole first waveform with the second, without a clock."""
    scores = [sum(int(x)*int(y) for x, y in zip(shift(a, d), b)) for d in PHASES]
    assert scores.count(max(scores)) == 1
    return scores.index(max(scores))


@cache
def travel(phase, kick):
    field = shift(WAVE, phase)
    frames = [field]
    for tick in range(1, N+1):
        field = shift(field, 1)
        if tick == 4:
            field = shift(field, kick)
        frames.append(field)
    return tuple(frames)


def audit():
    print("case        trials  gap  parity  absolute  best-pair  best-A  best-B")
    for label, kicks in [
        ("none", [(0, 0)]),
        ("shared", [(k, k) for k in PHASES]),
        ("slip", [(k, k+1) for k in PHASES]),
        ("opposite", [(k, -k) for k in PHASES]),
        ("independent", list(product(PHASES, repeat=2))),
    ]:
        pair, solo_a, solo_b = [defaultdict(Counter) for _ in range(3)]
        correct = parity = absolute = trials = 0
        for m, origin, (ka, kb) in product(PHASES, PHASES, kicks):
            a = travel(origin, ka)
            b = travel((origin+m) % N, kb)
            single = travel(m, kb)
            decoded = gap(a[-1], b[-1])
            assert decoded == (m+kb-ka) % N
            trials += 1
            correct += decoded == m
            parity += decoded % 2 == m % 2
            absolute += gap(WAVE, single[-1]) == m
            pair[a[-1], b[-1]][m] += 1
            solo_a[a][m] += 1
            solo_b[b][m] += 1
        # The best deterministic guess for an observation is its most frequent label.
        for table in (solo_a, solo_b):
            assert all(len(c) == N and len(set(c.values())) == 1 for c in table.values())
        best = [sum(max(c.values()) for c in table.values()) for table in (pair, solo_a, solo_b)]
        print(f"{label:11} {trials:6} {correct:5} {parity:6} {absolute:9}", *best)
    print("best-pair uses the final frame. best-A and best-B each use a full trajectory.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit", action="store_true")
    p.add_argument("--symbol", type=int, choices=PHASES, default=3)
    p.add_argument("--origin", type=int, choices=PHASES, default=1)
    p.add_argument("--kick", type=int, nargs=2, default=(2, 2), metavar=("A", "B"))
    args = p.parse_args()
    if args.audit:
        audit()
    ka, kb = args.kick
    print("symbol", args.symbol, "kicks at tick 4", ka, kb)
    print("tick A        B        gap  absolute (clock corrected)")
    a = travel(args.origin, ka)
    b = travel((args.origin+args.symbol) % N, kb)
    single = travel(args.symbol, kb)
    for t, (x, y, z) in enumerate(zip(a, b, single)):
        print(f"{t:4} {x} {y} {gap(x,y):3} {(gap(WAVE,z)-t)%N:5}")
