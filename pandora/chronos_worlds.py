"""Synthetic ring stimuli for Chronos. Keep these schedules with the examiner."""
from random import Random


def worlds(seed):
    """Return zero-based input taps, with no delimiters or reset between blocks."""
    rng = Random(seed)
    start = rng.randint(80, 140)
    sites = range(8)
    channels = [c for _ in range(4) for c in rng.sample(sites, 8)]
    regular = [[start + 20*i, c, 1] for i, c in enumerate(channels)]

    # Keep double taps inside permutations so they always hit distinct sites.
    simultaneous = rng.sample(range(1, 32, 2), 6)
    gaps = [1, 2, 6, 12, 24] * 5
    rng.shuffle(gaps)
    irregular = []
    tick = start
    for i, c in enumerate(channels):
        if i and i not in simultaneous:
            tick += gaps.pop()
        irregular.append([tick, c, 1])
    irregular.sort()
    weak = [[t, c, 1 if i % 2 else .5] for i, (t, c, _) in enumerate(irregular)]

    def stream(hits, end):
        return dict(ticks=end + 1 + 110, hits=hits)

    result = dict(regular=stream(regular, regular[-1][0]),
                  irregular=stream(irregular, tick), weak=stream(weak, tick),
                  silence=stream([], regular[-1][0]))

    # Equal windows preserve the omitted and delayed slots, including the last.
    first = [(start + i*128, c) for i, c in enumerate(rng.sample(sites, 8))]
    for name, delay, offset in (("omit", 0, 0), ("repeat", 6, 0),
                                ("delayed", 12, 0), ("opposite", 6, 4)):
        hits = []
        for t, c in first:
            hits.append([t, c, 1])
            if delay:
                hits.append([t + delay, (c + offset) % 8, 1])
        result[name] = stream(hits, first[-1][0] + 12)
    return result
