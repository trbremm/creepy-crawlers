"""Finite forecast replay. Only the compiled board chooses a plan."""
import argparse
from collections import defaultdict
from itertools import product

from pandora.catalog import catalog
from pandora.levels import levels
from .organ import grow

# Gestalt 01 adaptive observer. Edges are the previous public reply.
TREE = [6, [3, [2, [0], [0]], [0, [2], [2]]], [2, [3, [0], [0]], [0, [3], [3]]]]
BITS = list(product(range(2), repeat=3))


def member(name, address):
    x, y, z = (v if name != p else 0 for p, v in zip("xyz", BITS[address]))
    return int(name == "high" or x == y or z)


def colonies():
    for left, right in product(("ok", "x", "y", "z", "high"), repeat=2):
        previous, path, node = 0, "", TREE
        for _ in range(4):
            address = node[0]
            reply = int(member(left, address) == member(right, previous))
            previous, path = address, path + str(reply)
            node = node[1 + reply] if len(node) > 1 else None
        check = tuple(int(member(left, 2) == member(right, prior)) for prior in (previous, 2))
        yield path, int("high" in (left, right)), check


def scales():
    yield "gate/x", [((y, z), member("ok", i), x) for i, (x, y, z) in enumerate(BITS)]
    worlds = list(colonies())
    expected = {p: check for p, fault, check in worlds if not fault}
    assert len(expected) == 16
    for ticks, catches in [(1, 6), (2, 9)]:
        rows = [(p, fault, int(check[:ticks] != expected[p][:ticks])) for p, fault, check in worlds]
        assert sum(q for _, _, q in rows) == catches
        yield f"pair/{ticks}t", rows

    entries = catalog()
    cases = [levels(entries, "check", f"{i:03b}")["case"] for i in range(8)]
    def action(c, key):
        return ("close", "challenge").index(c[key]["action"])
    for probe, read in [("placed", lambda c: action(c, "placed")),
                        ("bit1", lambda c: c["reference"]["read"][1])]:
        yield "review/" + probe, [(action(c, "shared"), action(c, "reference"), read(c))
                                  for c in cases]


def counts(rows):
    return tuple(rows.count((y, q)) for q in range(2) for y in range(2))


def score(plan, rows, fee):
    choice = plan["choice"]
    def cost(y, q):
        action = plan[("low", "high")[q]] if choice == 3 else choice
        assert action in range(3)
        return fee * (choice == 3) + (3 if action == 2 else 8 * (action != y))
    return sum(cost(y, q) for y, q in rows)


def oracle(rows, fee, cut):
    direct = [sum(3 if a == 2 else 8 * (y != a) for y, _ in rows) for a in range(3)]
    conditional = [sum(fee + (3 if pair[q] == 2 else 8 * (y != pair[q])) for y, q in rows)
                   for pair in product(range(3), repeat=2)]
    return min(direct), min(direct if cut else direct + conditional)


def verify(board, rows, fee, cut=False):
    plan = board(counts(rows), fee)
    now, best = oracle(rows, fee, cut)
    assert score(plan, rows, fee) == plan["loss"] == best
    assert (plan["choice"] == 3) == (best < now)
    reverse = [(y, 1-q) for y, q in rows]
    flipped = board(counts(reverse), fee)
    assert flipped["choice"] == plan["choice"] and score(flipped, reverse, fee) == best
    assert (flipped["low"], flipped["high"]) == (plan["high"], plan["low"])
    return plan


def run(fees):
    board, cut, restored = grow(), grow(True), grow()
    trials = 0
    for weights in product(range(3), repeat=4):
        if not any(weights):
            continue
        rows = [(i % 2, i // 2) for i, n in enumerate(weights) for _ in range(n)]
        for fee in (0, 1, 3, 9):
            verify(board, rows, fee)
            # Each outcome now receives both replies equally often.
            coin = [(y, q) for y, _ in rows for q in (0, 1)]
            assert verify(board, coin, fee)["choice"] != 3
            trials += 1
    print(trials, "forecast/fee checks plus reversed replies and independent coins passed")
    print("scale           fee  cases  ask  pause  loss  cut  always-ask")
    for scale, cases in scales():
        groups = defaultdict(list)
        for key, y, q in cases:
            groups[key].append((y, q))
        for fee in fees:
            asked = paused = total = baseline = always = 0
            for rows in groups.values():
                plan = verify(board, rows, fee)
                assert restored(counts(rows), fee) == plan
                baseline += verify(cut, rows, fee, True)["loss"]
                total += plan["loss"]
                always += score(dict(plan, choice=3), rows, fee)
                asked += len(rows) * (plan["choice"] == 3)
                paused += sum((plan[("low", "high")[q]] if plan["choice"] == 3
                               else plan["choice"]) == 2 for _, q in rows)
            print(f"{scale:15} {fee:3} {len(cases):6} {asked:4} {paused:6} "
                  f"{total:5} {baseline:4} {always:11}")
        if scale.startswith("pair"):
            rows = groups["1101"]
            blind = board(counts([(y, q) for y, q in rows if not y]), 1)
            print("  1101 at fee 1", counts(rows), board(counts(rows), 1),
                  "omit outsiders:", blind["choice"], "realized loss", score(blind, rows, 1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fee", type=int, help="cost per offered check")
    parser.add_argument("--learn", action="store_true", help="run frozen forecast and sensor experiments")
    args = parser.parse_args()
    if args.learn:
        from . import memory, coverage, anchor, latency
        if args.fee is not None and args.fee < 0:
            parser.error("fee must be nonnegative")
        memory.run()
        coverage.run()
        anchor.run([0, 1, 2, 4, 10, 30] if args.fee is None else [args.fee])
        latency.run(4 if args.fee is None else args.fee)
        latency.stability(4 if args.fee is None else args.fee)
    else:
        run([0, 1, 4] if args.fee is None else [args.fee])
