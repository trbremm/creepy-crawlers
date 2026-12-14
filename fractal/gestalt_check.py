"""Challenge the frozen Gestalt 01 observer using only public replies."""
import json
import runpy
import tempfile
from functools import cache
from itertools import product
from pathlib import Path

from fractal.gestalt import ROOT, addresses, echo, names

LAB = ROOT / "spawn/local/gestalt-001"
BUS = range(8)


def subject(tree, pair):
    code = echo["build"](tree, pair, True)
    # Colony is OR(NOT(XOR(left, right)), guest). Clamp the member output.
    xor = code["cells"]["reply"][1][1]
    assert xor[0] == "t0110"
    for j, member in enumerate(pair, 1):
        if member == "high":
            xor[j] = 1
    return code


def run(root):
    from basis.language import network
    from volumes.memory_classes import transition

    def grow(code):
        pins = code["inputs"]
        board = network(code["cells"], ["reply"] if pins == "reply" else pins, code["basis"])
        state, step, _ = transition(board, list(board["inputs"]))

        def tick(s, bits):
            after, out = step(s, bits)
            return after, dict(zip(board["outputs"], map(int, out)))
        return state, tick

    tree = json.loads((root / "colony/community.json").read_text())
    initial, ask = grow(json.loads((LAB / "observer.json").read_text()))
    labels = {}
    paths = {}
    worlds = {}
    for pair in product(names + ["high"], repeat=2):
        state, tell = grow(subject(tree, pair))
        reader, answer, path = initial, 0, []
        for tick in range(5):
            reader, msg = ask(reader, [answer])
            assert msg["ready"] == int(tick == 4)
            if tick == 4:
                break
            bus = tuple(msg[p] for p in "abc")
            state, out = tell(state, bus)
            answer = out["reply"]
            path.append((addresses.index(bus), answer))
        label = echo["PAIRS"][sum(msg[f"id{j}"] << j for j in range(4))]
        if "high" not in pair:
            assert label == pair
        paths[pair], labels[pair], worlds[pair] = path, label, (state, tell)

    @cache
    def follow(pair, suffix):
        if not suffix:
            return worlds[pair][0], ()
        state, replies = follow(pair, suffix[:-1])
        state, out = worlds[pair][1](state, addresses[suffix[-1]])
        return state, replies + (out["reply"],)

    def catches(suffix):
        flagged = set()
        for pair, label in labels.items():
            assert paths[pair] == paths[label]
            previous = paths[pair][-1][0]
            expected = tuple(echo["predictions"](i, j)[echo["PAIRS"].index(label)]
                             for j, i in zip((previous,) + suffix, suffix))
            assert follow(label, suffix)[1] == expected
            if follow(pair, suffix)[1] != expected:
                flagged.add(pair)
        assert flagged <= unknown
        return flagged

    unknown = {p for p in labels if "high" in p}
    assert len(unknown) == 9
    first = {i: catches((i,)) for i in BUS}
    unused = [i for i in BUS if all(i not in dict(path) for path in paths.values())]
    print("Fifth probe catches by address 000..111:", [len(first[i]) for i in BUS])
    print("Unused addresses:", unused)
    print("Invisible to every fifth probe:", sorted(unknown.difference(*first.values())))
    # Identical four-reply histories force the same fifth choice.
    adaptive = 0
    for label in sorted(set(labels[p] for p in unknown)):
        group = {p for p in unknown if labels[p] == label}
        score = max(len(group & hits) for hits in first.values())
        adaptive += score
        if score < len(group):
            print("Conflicting checks for", label, sorted(group))
    print("Best label-dependent fifth check:", adaptive, "of 9")
    for length in range(1, 5):
        trials = [(len(catches(s)), s) for s in product(BUS, repeat=length)]
        best = max(score for score, _ in trials)
        winners = [s for score, s in trials if score == best]
        print(length, "extra ticks:", best, "of 9,", len(winners), "best of", len(trials))
        if best == 9:
            witness = winners[0]
            print("Fixed check:", " ".join(f"{i:03b}" for i in witness))
            assess = runpy.run_path(str(LAB.parent / "gestalt-002/decision.py"))["assess"]
            for pair, label in labels.items():
                prev = paths[pair][-1][0]
                keys = list(zip(witness, (prev,) + witness))
                observed = dict(zip(keys, follow(pair, witness)[1]))
                forecast = {(i, j): echo["predictions"](i, j)[echo["PAIRS"].index(label)]
                            for i, j in product(BUS, repeat=2)}
                status = assess(observed, forecast)
                assert status == ("reopen" if pair in unknown else "provisional")
            print("Gestalt 02 assessment: 9 reopen, 16 provisional")
            for p in sorted(unknown):
                q = labels[p]
                print(p, "read as", q, "expected", follow(q, witness)[1],
                      "received", follow(p, witness)[1])
            return
    raise AssertionError("no common check through four ticks")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        echo["setup"](Path(folder))
        run(Path(folder))
