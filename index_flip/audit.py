"""python -B -m index_flip.audit. Frozen fixtures, no training or file writes."""
from collections import Counter
import json
from traceback import extract_tb

from librarian.addresses import compile_controller, develop
from librarian.grow import HERE, consumer, join, paths
from librarian.late import runner
from librarian.test import load, score
from librarian_late.replay import LABELS, OUT, index


def inspect_bank(cols, choose):
    calls = []

    def observe(xs):
        pair = choose(xs)
        calls.append(tuple(pair))
        return pair

    # Execute the original contract. A rejection terminates that arm.
    try:
        accepted = index(cols, observe)
    except AssertionError as error:
        frame = extract_tb(error.__traceback__)[-1]
        if frame.name != "index" or "sum(cols[i]) == 1" not in frame.line:
            raise
        accepted = None
    normal, alternate = calls
    assert normal[0] == alternate[0] and len(set(normal + alternate)) == 3
    assert (accepted is not None) == all(sum(cols[i]) == 1 for i in normal + alternate)
    return accepted, tuple(calls)


def trial(cols, bank, port, gates, wrong=False):
    (head, left), (_, right) = bank
    store, read = port
    held = store(head, left, right, cols[left if wrong else right])
    served, winners, probes = "", [], 0
    for q, name in enumerate(LABELS):
        pair = read(held, q)
        target = cols[left if wrong else right]
        assert pair == bank[int(target.count(target[q]) == 1)]
        order = list(pair) + [i for i in range(8) if i not in pair]
        traces = paths(cols, order, gates)
        for i, trace in enumerate(traces):
            assert i in trace[-1][2]
            assert tuple(step[0] for step in trace) == pair[:len(trace)]
        probes += sum(map(len, traces))
        wins = "".join(c for c, won in zip(LABELS, score(traces)) if won)
        winners.append(wins)
        if name in wins:
            served += name
    return served, tuple(winners), probes


def main():
    if not __debug__:
        raise RuntimeError("The original index contract requires assertions")
    method = load()
    choose, cost = compile_controller(develop(method))
    # librarian.late uses a separate second controller, unlike replay.index.
    cut = dict(method, tree=join(method["split"], method["change"], [(0,1),(2,3),(0,0)]))
    other, cut_cost = compile_controller(develop(cut))
    store, read, tick = runner(json.loads((HERE / "late.json").read_text())["genome"])
    gates = consumer()
    data = json.loads((OUT / "trace.json").read_text())
    print("bank", 2*cost, "native bank", cost+cut_cost, "reader", 5*tick)
    for fixture in ("witness", "permutation"):
        original = list(map(tuple, data[fixture]["columns"]))
        fixed = index(original, choose)
        assert fixed == tuple(map(tuple, data[fixture]["bank"]))

        def play(rows, bank, wrong=False):
            return trial(rows, bank, (store, read), gates, wrong)

        fail = play(original, fixed, True)
        assert len(fail[0]) == 1
        restored = play(original, fixed)
        assert len(restored[0]) == 3
        print(fixture, fixed, "wrong", fail, "restore", restored)
        counts = Counter()
        for mask in range(256):
            rows = [tuple(x ^ ((mask >> i) & 1) for x in col)
                    for i, col in enumerate(original)]
            accepted, observed = inspect_bank(rows, choose)
            native = tuple(choose(rows)), tuple(other(rows))
            if observed != fixed or native != fixed:
                raise AssertionError((fixture, mask, observed, native, fixed))
            if accepted is None:
                if not counts["rejected"]:
                    print("first rejection", mask, observed, rows)
                counts["rejected"] += 1
            else:
                assert play(rows, accepted) == restored
                counts["accepted"] += 1
            # Explicit diagnostic on raw selector outputs, even if index rejected.
            assert play(rows, observed, True) == fail
            before = play(rows, observed)
            after = play(rows, fixed)
            assert before == after == restored == play(rows, native)
            counts["matched"] += 1
        print(fixture, counts)
        assert counts == dict(rejected=224, accepted=32, matched=256)


if __name__ == "__main__":
    main()
