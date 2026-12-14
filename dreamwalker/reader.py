"""Blind readers' reconstructions, checked independently of the observer."""
from itertools import product


def run(lamps="1011010", clamp=False):
    m = q = 0
    for x in map(int, lamps):
        yield (0 if clamp else m) ^ x, q ^ x
        m, q = (0 if clamp else x), x


def first_difference(tables, *, count_entries=False):
    for pair, column in zip(("00", "01", "10", "11"), zip(*tables)):
        if len(column if count_entries else set(column)) > 1:
            return pair
    return None


if __name__ == '__main__':
    import json
    from pathlib import Path
    record = json.loads(Path("docs/dreamwalker/replay.json").read_text())
    for condition, cut in [('normal', False), ('injury', True)]:
        assert first_difference(['0101', '0110'], count_entries=cut) == record['mirror'][condition]
    for n in range(1, 10):
        for bits in product('01', repeat=n):
            w = ''.join(bits)
            for clamp in [False, True]:
                outputs = list(run(w, clamp))
                for i, (r, s) in enumerate(outputs):
                    j = int((w[i-1] if i else '0') + w[i], 2)
                    assert r == int(('0101' if clamp else '0110')[j])
                    assert s == int('0110'[j])
    print("1022 words, two clamp conditions, both reader reconstructions checked")
