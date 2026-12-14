"""Emit judgments in a clean process without loading the teacher."""
from itertools import product
import json
import sys

from .listen import grow


def replay():
    evidence = {}
    for mode in ("cut", "crossed", "intact", "restored"):
        listener, steps = grow()
        rows = []
        for history, sender, door in product(product(range(2), repeat=5), ((1, 0), (1, 1)), range(2)):
            events = []

            def ask():
                events.append("ask")
                return 0 if mode == "cut" else sender[1] ^ int(mode == "crossed")

            def pulse():
                events.append("pulse")
                return sender[door]

            buy, decision = listener(history, ask, pulse)
            assert events == ["ask"]*buy + ["pulse"]
            rows.append(["".join(map(str, history)), sender[1], door, buy, decision])
        evidence[mode] = rows
    assert not any(name.split(".")[0] in ("babel_price", "babel_odds", "babel", "librarian")
                   for name in sys.modules)
    return dict(steps=steps, rows=evidence)


if __name__ == "__main__":
    print(json.dumps(replay()))
