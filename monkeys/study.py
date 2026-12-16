"""Independent target sampler. Only JSON examples reach the cold solver."""
import json
import operator
import random
from collections import Counter
from itertools import product

from pandora.synthesis import solve


TRAIN = [(-3, 5), (1, -2), (0, 3), (4, 1), (-2, -4), (2, 0)]
GRID = [pair for pair in product(range(-6, 7), repeat=2) if pair not in TRAIN]
BINARY = (operator.add, operator.sub, operator.mul)
UNARY = (abs, operator.neg, lambda v: v*v)


def study(seed):
    rng = random.Random(seed)
    for _ in range(8):
        inner, outer = rng.choices(BINARY, k=2)
        transform = rng.choice(UNARY)
        term = rng.choice(("x", "y", "1", "2"))

        def target(x, y):
            third = {"x": x, "y": y, "1": 1, "2": 2}[term]
            return outer(transform(inner(x, y)), third)

        rows = "\n".join(f"[{x},{y}] -> {target(x,y)}" for x, y in TRAIN)
        record = dict(seed=seed, target=[inner.__name__, ["abs", "neg", "square"][UNARY.index(transform)],
                                         outer.__name__, term])
        try:
            result = solve("f(x, y)", rows)
        except ValueError as exc:
            yield dict(record, outcome="miss", error=str(exc))
            continue
        scope = {"__name__": "study"}
        exec(result.code, scope)
        f = scope["f"]
        assert all(f(x, y) == target(x, y) for x, y in TRAIN)
        failures = []
        for x, y in GRID:
            try:
                actual = f(x, y)
            except ArithmeticError as exc:
                actual = type(exc).__name__
            if actual != target(x, y):
                failures.append([x, y, actual, target(x, y)])
        yield dict(record, outcome="shortcut" if failures else "pass",
                   code=result.expression, attempts=result.attempts,
                   failed=len(failures), first=failures[:1])


if __name__ == "__main__":
    results = [r for seed in (11, 29, 47) for r in study(seed)]
    print(json.dumps(dict(grid=len(GRID), totals=Counter(r["outcome"] for r in results),
                          results=results), indent=2))
