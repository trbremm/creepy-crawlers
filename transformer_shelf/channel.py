"""Exact finite-channel audit for a three-register hive. No model fits."""
from collections import Counter
from itertools import product
from math import log2

WORLD = list(product(range(2), repeat=3))
QUESTIONS = ("A", "B", "C", "AB", "AC", "BC")


def answers(x):
    a, b, c = x
    return a, b, c, a ^ b, a ^ c, b ^ c


def entropy(values):
    counts = Counter(values)
    n = counts.total()
    return sum(k/n * log2(n/k) for k in counts.values())


def information(x, y):
    return entropy(x) + entropy(y) - entropy(zip(x, y))


def partitions(groups=(), remaining=WORLD):
    """Canonical first appearances remove permutation of the four wire codes."""
    if not remaining:
        yield groups
        return
    x, *tail = remaining
    for i, g in enumerate(groups):
        yield from partitions(groups[:i] + (g + (x,),) + groups[i+1:], tail)
    if len(groups) < 4:
        yield from partitions(groups + ((x,),), tail)


def audit(groups):
    """Count inevitable errors before reread, and all legal reread addresses."""
    errors = [0, 0]
    reads = [0, 0]
    common = {0, 1, 2}
    feasible = True
    for group in groups:
        for i, y in enumerate(zip(*map(answers, group))):
            if len(set(y)) == 1:
                continue
            k = i // 3
            errors[k] += min(sum(y), len(y) - sum(y))
            reads[k] += len(y)
            # One lane is sufficient iff either orientation separates both classes.
            lanes = {j for j, v in enumerate(zip(*group))
                     if v == y or v == tuple(1-b for b in y)}
            common &= lanes
            feasible &= bool(lanes)
    return tuple(errors), tuple(reads), feasible, bool(common)


def frontier(points):
    best = 25
    for x, y in sorted(set(points)):
        if y < best:
            yield x, y
            best = y


def bounds():
    rows = [audit(groups) for groups in partitions()]
    legal = [r for r in rows if r[2]]
    fixed = [r for r in rows if r[3]]
    peak = min(sum(r[0]) for r in rows)
    return dict(partitions=len(rows), feasible=len(legal), fixed=len(fixed),
                best_hits=48-peak, best_count=sum(sum(r[0]) == peak for r in rows),
                best_recoverable=sum(sum(r[0]) == peak for r in legal),
                best_safe_hits=48-min(sum(r[0]) for r in legal),
                no_read_errors=list(frontier(r[0] for r in rows)),
                required=list(frontier(r[1] for r in rows)),
                adaptive=list(frontier(r[1] for r in legal)),
                fixed_address=list(frontier(r[1] for r in fixed)),
                optimal=sum(sum(r[1]) == 24 for r in legal))


if __name__ == "__main__":
    print(bounds())
