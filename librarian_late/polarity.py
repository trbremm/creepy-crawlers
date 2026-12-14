"""Run python -B -m librarian_late.polarity after both route replays."""
from itertools import permutations
import json

from librarian.late import runner
from .replay import (HERE, OUT, LABELS, compile_bit, compile_controller, consumer,
                     genome, index, paths, run, score)


def compare():
    simple = genome()
    choose, _ = compile_controller(simple["index"])
    direct = compile_bit(simple["selector"], simple["ports"], simple["index"]["basis"])
    store, read, steps = runner(json.loads((HERE / "late.json").read_text())["genome"])
    gates = consumer()
    traces = json.loads((OUT / "trace.json").read_text())
    for fixture in ("witness", "permutation"):
        cols = list(map(tuple, traces[fixture]["columns"]))
        normal, alternate = index(cols, choose)
        head, left = normal
        right = alternate[1]

        def winners(pair, rows):
            order = list(pair) + [i for i in range(8) if i not in pair]
            return tuple(score(paths(rows, order, gates)))

        fixed = {p: winners(p, cols) for p in permutations(range(8), 2)}
        assert max(map(sum, fixed.values())) == 2
        for invert in (1, 0):
            rows = cols.copy()
            rows[right] = tuple(x ^ invert for x in rows[right])
            assert all(winners(p, rows) == bits for p, bits in fixed.items())
            held = store(head, left, right, rows[right])
            wrong = store(head, left, right, rows[left])
            selected = {k: "" for k in ("tails", "positive", "minority", "wrong")}
            for q, name in enumerate(LABELS):
                bits = tuple(int(i == q) for i in range(4))
                j = next(run(direct, [bits + rows[right]]))
                routes = dict(tails=(left, right), positive=(normal, alternate)[j],
                              minority=read(held, q), wrong=read(wrong, q))
                for arm, pair in routes.items():
                    if fixed[pair][q]:
                        selected[arm] += name
            print(fixture, "inverted", invert, selected, "steps", len(direct["steps"]), steps)
            assert selected["tails"] == "BD" and len(selected["minority"]) == 3
            assert len(selected["wrong"]) == 1
            assert selected["positive"] == (selected["wrong"] if invert else selected["minority"])


if __name__ == "__main__":
    compare()
