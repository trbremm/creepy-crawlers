"""Run python -S -m label_feedback.convention. A single trusted practice prefix."""
from itertools import product

from babel_price.study import ORGANS, PAIR, narrow
from .study import LISTEN, RECOVER


def infer(models, reply, pulse, action, report):
    if report is None:
        return None
    senders = models if reply is None else narrow(models, 1, reply)
    doors = {d for d in range(2) if narrow(senders, d, pulse)}
    if not doors:
        raise ValueError("outside sender family")
    if len(doors) != 1:
        return None
    return RECOVER((action, report))[0] ^ doors.pop()


def repair(row, writes, polarity):
    return tuple(RECOVER((v, polarity * int(i < writes)))[0]
                 for i, v in zip(range(4, -1, -1), row))


def anchors(models, paid):
    groups = {}
    for sender, door, action, flip in product(models, range(2), range(2), range(2)):
        obs = (ORGANS[sender][1] if paid else None, ORGANS[sender][door],
               action, action ^ door ^ flip)
        groups.setdefault(obs, set()).add(flip)
    unique = set()
    for obs, possible in groups.items():
        prediction = infer(models, *obs)
        assert prediction == (next(iter(possible)) if len(possible) == 1 else None)
        if prediction is not None:
            unique.add(obs[:2])
    return unique


def witness(reveal):
    row = (0,)*5
    writes = 0
    for t, seen in enumerate(reveal):
        # The constant sender makes all but the last observation ambiguous.
        sender = PAIR[int(t+1 < len(reveal))]
        door = 1
        buy, action = LISTEN(row, lambda: sender[1], lambda: sender[door])
        assert (buy, action) == (0, 0)
        report = action ^ door ^ 1 if seen else None
        if seen:
            row = row[1:] + RECOVER((action, report))
            writes = min(5, writes+1)
        flip = infer(PAIR, None, sender[door], action, report)
        if t+1 < len(reveal):
            assert flip is None
    assert flip == 1 and row == (0,)*5

    def next_turn(n):
        labels = repair(row, n, flip)
        result = LISTEN(labels, lambda: 1, lambda: 1)
        return "".join(map(str, labels)), result

    return [next_turn(n) for n in (writes, len(reveal), 5)]


def main():
    for family, free, paid in [
        (PAIR, {(None, 0)}, {(0, 0), (0, 1)}),
        (PAIR+((0, 1),), set(), {(0, 0), (0, 1), (1, 0)})]:
        assert anchors(family, False) == free and anchors(family, True) == paid
    # Hold the last observable event and elapsed time fixed.
    two, three = witness([1, 0, 1]), witness([1, 1, 1])
    print("writes, elapsed, blanket", two, three)
    assert two[0] == ("00011", (0, 0)) and three[0] == ("00111", (1, 1))
    assert two[1] == three[0] and two[2] == three[2] == ("11111", (0, 1))
    # Enumerate retained practice prefixes and all uncertain suffixes.
    n = 0
    for labels, writes, polarity in product(product(range(2), repeat=5), range(6), range(2)):
        values = labels[:5-writes] + tuple(x ^ polarity for x in labels[5-writes:])
        assert repair(values, writes, polarity) == labels
        n += 1
    print(n, "repairs")


if __name__ == "__main__":
    main()
