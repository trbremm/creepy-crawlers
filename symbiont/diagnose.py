"""Compare four public observations to exhaustive replay within core.Gene."""
from collections import Counter
from itertools import combinations, product

from symbiont import core


def audit():
    probes = [(0, 0, 0, None), (0, 1, 0, None), (0, 1, 1, None), (0, 1, 1, 1)]
    counts = Counter()
    failures = {h: [] for h in core.HOSTS}
    witnesses = {}
    for retain, reader, flips, assist in product(
            (True, False), core.READERS, core.DIALECTS, ("asked", "always", "never")):
        gene = core.Gene(retain, reader, *flips, assist)
        program = core.grow(gene)
        for label, host in core.HOSTS.items():
            def observe(a, b, q, local, private=0):
                r = core.exchange(host, program, (a, b), q, private, 3, local)
                want = (a, b)[q] if local is None else local
                return r["decision"] == (want ^ private), (r["wire"] is None) == (local is not None)

            observations = [observe(*p) for p in probes]
            # Require delivery on requests and silence even on conflicting local answers.
            full = [observe(*p) for p in product(range(2), range(2), range(2), (None, 0, 1), range(2))]
            good = all(map(all, full))
            assert good == all(map(all, observations))
            if not good:
                # The private XOR is shared by truth and answer. Check before collapsing it.
                assert full[::2] == full[1::2]
                failures[label].append([not all(obs) for obs in full[::2]])
            counts["checked"] += 1
            counts["full"] += good
            counts["decisions"] += all(d for d, _ in observations)
            for i in range(len(probes)):
                if not good and all(map(all, observations[:i]+observations[i+1:])):
                    counts[i] += 1
                    witnesses.setdefault(i, (label, gene))
    assert counts == Counter({0: 8, 1: 8, 2: 40, 3: 8}, checked=384, decisions=16, full=8)
    for label, rows in failures.items():
        masks = [sum(int(b) << i for i, b in enumerate(col)) for col in zip(*rows)]
        missed = min(len(rows) - (a | b | c).bit_count() for a, b, c in combinations(masks, 3))
        print(label, "best triple misses", missed)
        assert missed > 0
    print(counts)
    for i in range(4):
        print("omit", probes[i], witnesses[i])


if __name__ == "__main__":
    audit()
