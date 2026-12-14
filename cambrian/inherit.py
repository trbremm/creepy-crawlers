"""Ask a new receiver which stored behavior to inherit. Closed family only."""
from functools import lru_cache
from itertools import combinations
import json

from .discover import learn, words, LETTERS
from .audit2 import audit
from .generation2 import partitions, consumer, verify
from .inquiry import diagnose


def experiment():
    panel = {f"{code}-{q}": consumer(code, q)
             for code in (*partitions(), "deliveries") for q in (3, 4)}
    library = {}
    preparation = 0
    for name, probe in panel.items():
        model, _, data = learn(probe, lessons=("ABC", "CDA"))
        preparation += len(data)
        library[name] = model
    tests = [w for n in range(5) for w in words(n)]
    # Only one representative of each answer vector can affect the split.
    columns = {}
    for w in tests:
        values = tuple(model(w) for model in library.values())
        if len(set(values)) > 1:
            columns.setdefault(values, w)
    rows = {w: dict(zip(library, v)) for v, w in columns.items()}
    representatives = dict(zip(zip(*columns), library))
    fixed = next(subset for i in range(len(rows)+1)
                 for subset in combinations(rows, i)
                 if len({tuple(rows[w][k] for w in subset) for k in library}) == len(representatives))

    def compare(names):
        signatures = {k: tuple(row[k] for row in rows.values()) for k in names}

        @lru_cache(None)
        def best(asked):
            # Each unresolved target pays one more query in this fixed order.
            groups = {}
            for k, signature in signatures.items():
                answer = tuple(rows[w][k] for w in sorted(asked))
                groups.setdefault(answer, []).append(signature)
            n = sum(len(g) for g in groups.values() if len(set(g)) > 1)
            if not n:
                return 0, ()
            return min((n + cost, (w,) + rest) for w in rows if w not in asked
                       for cost, rest in (best(asked | {w}),))

        adaptive = sum(len(diagnose(names, rows, panel[k])) for k in names)
        return dict(adaptive=adaptive, best=best(frozenset()), subsets=best.cache_info().currsize)

    def try_one(probe, name=None):
        trace = diagnose(library, rows, probe)
        live = trace[-1][-1]
        chosen = library[live[0]]
        mismatch = next((w for w in tests if chosen(w) != probe(w)), None)
        if name:
            code, q = name.split("-")
            dummy = {(s, c): 0 for s in (0, 1) for c in LETTERS}
            data = {w: int(probe(w)) for w in tests if len(w) <= 2}
            assert not audit(code, int(q), chosen, dummy, data)["discovered"]["shortest"]
        return dict(asked=[w for w, _, _ in trace], remaining=len(live), first=live[0],
                    steps=verify(chosen), mismatch=mismatch)

    return dict(preparation=preparation, predictions=len(tests)*len(library),
                behaviors=len(representatives), useful=list(rows), fixed=fixed,
                cost=compare(tuple(library)), unique=compare(tuple(representatives.values())),
                panel={k: try_one(probe, k) for k, probe in panel.items()},
                outside=try_one(lambda w: w.startswith("BAC")))


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
