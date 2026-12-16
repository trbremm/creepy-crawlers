"""Diagnostic use only. The exhaustive host checks remain authoritative."""
from collections import Counter
from dataclasses import replace
from itertools import permutations, product

from librarian.grow import consumer, order, paths, phenotype
from librarian.test import load
from symbiont import core


def identify():
    host = core.HOSTS["A"]
    reader, _ = core.teach(host)
    pairs = list(product((0, 1), repeat=2))
    boards = [core.grow(core.calibrate(h, reader)[0]) for h in core.HOSTS.values()]

    def rows(target, private, gap):
        return [tuple(core.exchange(host, b, pair, target, private, gap)["decision"]
                      for b in boards) for pair in pairs]

    def score(questions, indices, gates):
        traces = paths(questions, indices, gates)
        assert all(j in t[-1][2] and len(t) == 2 for j, t in enumerate(traces))
        return sum(len(t[-1][2]) == 1 for t in traces)

    assert score(rows(0, 0, 3), [1, 2, 0, 3], {}) == 0
    method = load()
    useful, _ = phenotype(method["tree"], "abcd")
    link, _ = phenotype(method["link"], "ab")
    gates = consumer()
    counts = Counter()
    for target, private, gap in product((0, 1), (0, 1), (0, 3, 32)):
        bank = rows(target, private, gap)
        for perm in permutations(range(4)):
            cols = [bank[i] for i in perm]
            natural = list(range(4))
            ranked = order(cols, useful, link)
            for name, indices, policy in (
                ("file", natural, {}), ("manual", [perm.index(i) for i in natural], {}),
                ("index", ranked, {}), ("selector", natural, gates), ("both", ranked, gates),
                ("misaddressed", [(i+1)%4 for i in ranked], {})):
                counts[name] += score(cols, indices, policy)
            counts["cases"] += 4

    # A missing retention link always returns zero. A transcript can still fit.
    cold = core.grow(replace(reader, retention=False))
    bank = rows(0, 0, 3)
    replies = [core.exchange(host, cold, p, 0, 0, 3)["decision"] for p in pairs]
    fits = [j for j in range(4) if all(bank[i][j] == replies[i] for i in (0, 1))]
    assert len(fits) == 1 and not any(all(row[j] == y for row, y in zip(bank, replies)) for j in fits)
    assert counts == Counter(cases=1152, manual=1152, index=1152, selector=1152,
                             both=1152, file=768, misaddressed=768)
    assert fits == [0] and replies[2] != bank[2][0]
    print(counts, "cold", replies, "false singleton", fits)


if __name__ == "__main__":
    identify()
