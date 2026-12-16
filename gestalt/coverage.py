"""An equality edge tests whether two changes have the same polarity."""
from itertools import product
from functools import lru_cache

from .__main__ import TREE
from .memory import INDEX, ARCHIVE, observe, mismatch


def link(groups, now, prior):
    a, b = groups[now], groups[8 + prior]
    if a == b:
        return None
    return tuple(a if x == b else x for x in groups)


def prefix(path):
    node, prior = TREE, 0
    groups = tuple(range(16))
    for bit in path:
        groups = link(groups, node[0], prior)
        assert groups is not None
        prior, node = node[0], node[1 + int(bit)] if len(node) > 1 else None
    return groups, prior


@lru_cache(None)
def extend(groups, prior):
    if len(set(groups)) == 1:
        return ()
    for now in range(8):
        updated = link(groups, now, prior)
        if updated is not None:
            tail = extend(updated, now)
            if tail is not None:
                return (now,) + tail
    return None


def schedules():
    return {path: extend(*prefix(path)) for path in INDEX}


def complement(pair):
    return tuple(x ^ 255 for x in pair)


def run():
    plans = schedules()
    for path, suffix in plans.items():
        assert len(suffix) == 11
        print(path, "".join(map(str, suffix)))
    missed = set()
    shortened = {p: 0 for p in plans}
    for pair in product(range(256), repeat=2):
        path, _ = observe(pair)
        suffix = plans[path]
        if not mismatch(pair, suffix):
            missed.add(pair)
        if not mismatch(pair, suffix[:-1]):
            shortened[path] += 1
    assert set(shortened.values()) == {4}
    twins = {complement(p) for p in ARCHIVE}
    assert missed == set(ARCHIVE) | twins and len(missed) == 32
    print("Matching worlds after 10 extra ticks per path", sum(shortened.values()))
    print("Matching worlds after 11 extra ticks", len(missed), "including", len(twins), "twins")
    print("1101 masks", INDEX["1101"], complement(INDEX["1101"]))


if __name__ == "__main__":
    run()
