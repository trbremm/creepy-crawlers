"""Borrow a threshold across orientations in the archived doubt experiment."""
from collections import Counter
from itertools import combinations
from statistics import mean

import doubt as d
from doubt import GROUPS, o, t


def replay():
    bank, scores, _ = t.load(d.ROOT, "fresh", GROUPS)

    def signal(names, bit):
        # The first and last values are supplied by the existing probe.
        p = o.scene(names, (0, bit, 0), 1)
        return float(d.inspect_line(p, 1, scores.__getitem__)[0])

    signals = {n: tuple(signal(n, b) for b in (0, 1))
               for g in GROUPS for n in t.permutations(g)}
    mid = {n: mean(v) for n, v in signals.items()}
    print("ordered contexts", len(mid), "nonpositive slopes",
          sum(y <= x for x, y in signals.values()))
    for n, v in signals.items():
        if n[1] in ("drum", "frobin"):
            print(n, v, "borrow", mid[n[::-1]])

    totals = {}
    groups = {}
    pairs = {}
    for mode in ("original", "perfect aim", "same view", "pooled",
                 "next triple", "next name", "reverse", "reverse perfect"):
        counts = totals[mode] = Counter()
        groups[mode] = Counter()
        pairs[mode] = set()
        for k, g in enumerate(GROUPS):
            pooled = mean(m for n, m in mid.items() if set(n) != set(g))
            for names in t.permutations(g):
                readers = []
                for i in range(3):
                    cue = o.scene(names, (0, 0, 0), i)
                    j = i if "perfect" in mode else t.aim(bank[cue], d.HEADS)
                    a, b, c = n = tuple(names[(j+h) % 3] for h in (-1, 0, 1))
                    other = GROUPS[(k+1) % len(GROUPS)]
                    control = tuple(other[g.index(x)] for x in n[::-1])
                    threshold = {"same view": mid[n], "pooled": pooled,
                                 "next triple": mid[control], "next name": mid[a,c,b],
                                 "reverse": mid[n[::-1]], "reverse perfect": mid[n[::-1]]
                                 }.get(mode, 0.)
                    answers = {x: int(signals[n][x[j]] >= threshold) for x in o.CUBE}
                    readers.append(answers)
                    counts["miss"] += int(i != j)
                    errors = sum(answers[x] != x[i] for x in o.CUBE)
                    counts["bit"] += errors
                    counts["on target errors"] += errors if i == j else 0
                    groups[mode][k] += errors
                    if not errors:
                        pairs[mode].add((names, i))
                    for x in o.CUBE:
                        for h in range(3):
                            if not x[h]:
                                y = list(x)
                                y[h] = 1
                                changed = answers[x] != answers[tuple(y)]
                                counts["flips" if h == i else "leaks"] += changed
                for i, j in combinations(range(3), 2):
                    for x in o.CUBE:
                        e = int(readers[i][x] != x[i]) + int(readers[j][x] != x[j])
                        counts["xor"] += e == 1
                        counts["cancel"] += e == 2
        print(mode, "complete", len(pairs[mode]), dict(counts))
    for mode, errors in groups.items():
        diff = [errors[k]-groups["reverse"][k] for k in range(len(GROUPS))]
        print(mode, "reverse wins/losses", sum(x > 0 for x in diff),
              sum(x < 0 for x in diff), "fixed/broken",
              len(pairs["reverse"]-pairs[mode]), len(pairs[mode]-pairs["reverse"]))
    assert totals["original"]["bit"] == 440 and totals["original"]["miss"] == 9


if __name__ == "__main__":
    replay()
