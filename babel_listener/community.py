"""Run python -m babel_listener.community. A restricted substitution at the door."""
from itertools import product
import json

from basis.language import run
from colony.study import HERE, compile_tree
from .listen import FILE, compile_block

# x pulse, y paid reply, z all labels high, w some label high, v purchased.
def graft(tree, pins):
    if isinstance(tree, str):
        return pins[tree]
    gate, *children = tree
    return [gate, *(graft(c, pins) for c in children)]


def compare():
    genome = json.loads(FILE.read_text())
    authorize, _ = compile_block(genome["before"], genome["gates"])
    native, cost = compile_block(genome["after"], genome["gates"])
    source = json.loads((HERE / "community.json").read_text())
    def restrict(tree):
        return ["0001", "w", tree]

    assert source[0] == "0111" and source[2] == "z"
    guarded = restrict(graft(source, dict(x="x", y=["0001", "v", "y"], z="z")))
    variants = dict(bare=source, no_pass=restrict(source[1]),
                    short=restrict(source), guarded=guarded,
                    restored=json.loads(json.dumps(guarded)))
    rows = list(product((0, 1), repeat=5))
    truth = {r: native((r[4], r[3], r[2], r[1], r[0]))[0] for r in rows}
    trials = []
    for history, sender, door in product(rows, ((1, 0), (1, 1)), (0, 1)):
        buy, low, high = authorize(history)
        # A paid example precedes the unknown pulse. No query for an unpaid case.
        reply = sender[1] if buy else None
        pulse = sender[door]
        trials.append(tuple((pulse, pad if reply is None else reply, high, low, buy)
                            for pad in (0, 1)))
    assert all(truth[x] == truth[y] for x, y in trials)
    assert cost == 26 and len(trials) == 128
    print("native", cost, "scheduled", len(trials))
    results = {}
    for name, tree in variants.items():
        p = compile_tree(tree, "xyzwv")
        output = dict(zip(rows, run(p, rows), strict=True))
        errors = [sum(output[t[i]] != truth[t[i]] for t in trials) for i in (0, 1)]
        outside = [r for r in rows if output[r] != truth[r]]
        results[name] = (len(p["steps"]), errors, len(outside))
        print(name, len(p["steps"]), errors, len(outside), outside[:1])


    assert results == dict(bare=(12, [1, 63], 10), no_pass=(12, [3, 61], 10),
                           short=(16, [0, 60], 10), guarded=(20, [0, 0], 8),
                           restored=(20, [0, 0], 8))


if __name__ == "__main__":
    compare()
