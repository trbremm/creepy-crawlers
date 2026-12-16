"""Cross two training sources while leaving the test population untouched."""
from itertools import product
from random import Random

from .anchor import ARCHIVE, PAUSE, WRONG, action, choose, evaluate, fit, inspect, school


def run(fee=4):
    slow = school()
    exclude = set(slow)
    other = [p for p in product(range(256), repeat=2) if p not in exclude]
    Random(7401).shuffle(other)
    n = len(slow) // 2
    broad = other[:n] + slow[n:]
    test = other[n:]
    assert set(test).isdisjoint(broad + slow) and len(set(broad[:n])) == n
    menus = {"pin": fit(slow), "broad": fit(broad)}
    print("tick price", fee, "calibration faults per arm", n, "held out", len(test))
    decisions = []
    for source, menu in menus.items():
        for clock, times in menus.items():
            ticks = {length: cost for length, cost, _ in times}
            # Early prefixes can be dropped by fit if asking has zero value.
            # Obtain their timing separately for the crossed intervention.
            crossed = []
            for length, _, policy in menu:
                if length not in ticks:
                    sample = slow if clock == "pin" else broad
                    ticks[length] = sum(inspect(p, length) or length for p in sample)
                crossed.append((length, ticks[length], policy))
            decisions.append((source, clock, choose(crossed, fee)))
    # Score after freezing all four policies. A hit timestamp reconstructs
    # every shorter prefix because the stream exits on first disagreement.
    hits = [inspect(p, 12) for p in test]
    assert all(hits) and all(not inspect(p, 12) for p in ARCHIVE)
    print("mean fault ticks", *(f"{name}={sum(inspect(p, 12) for p in pop)/len(pop):.3f}"
                                for name, pop in [("pin", slow[:n]), ("broad", broad[:n]),
                                                  ("test", test)]))

    def loss(a, truth):
        return PAUSE if a == 2 else WRONG * (a != truth)

    def cost(limit, low, high):
        found = sum(h <= limit for h in hits)
        billed = sum(min(h, limit) for h in hits)
        return (fee * limit + loss(low, 0) +
                (fee * billed + found * loss(high, 1)
                 + (len(hits) - found) * loss(low, 1)) / len(hits)) / 2

    print("outcome clock cap errors_on_faults balanced_cost")
    for source, clock, (limit, _, policy) in decisions:
        low, high = action(policy, False), action(policy, True)
        errors = sum((high if h <= limit else low) == 0 for h in hits)
        print(source, clock, limit, errors, round(cost(limit, low, high), 4))
    best = min((cost(k, a, b), k, a, b) for k in range(13)
               for a, b in product(range(3), repeat=2))
    print("test-only best cost, cap, match action, mismatch action", round(best[0], 4), *best[1:])


def stability(fee):
    subtle = school()
    n = len(subtle) // 2
    excluded = set(subtle)
    remaining = [p for p in product(range(256), repeat=2) if p not in excluded]
    Random(8192).shuffle(remaining)
    selected = []
    for i in range(8):
        sample = remaining[i*n:(i+1)*n] + subtle[n:]
        menu = fit(sample)
        selected.append(choose(menu, fee))
    test = remaining[8*n:]
    print("disjoint calibration caps", *(c[0] for c in selected))
    print("common broad faults", len(test), "subtle faults", n, "pause", PAUSE)
    print("cap low high broad_misses broad_mean subtle_misses subtle_mean")
    seen = set()
    for candidate in selected + [menu[-1]]:
        length, _, policy = candidate
        key = length, action(policy, False), action(policy, True)
        if key in seen:
            continue
        seen.add(key)
        normal = evaluate(candidate, ARCHIVE, fee)[0] / len(ARCHIVE)
        row = []
        for worlds in (test, subtle[:n]):
            total, _, errors, _ = evaluate(candidate, worlds, fee)
            row.extend([errors, round((normal + total / len(worlds)) / 2, 4)])
        print(*key, *row)


if __name__ == "__main__":
    run()
    stability(4)
