"""Run python -S -m label_feedback.memory. No live teacher reads the history."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random

from basis.language import network
from volumes.engine import prepare
from volumes.memory_classes import transition

HERE = Path(__file__).parent
GENE = HERE / "memory.json"
PINS = ["seen", "miss", "reply", "pulse"]


def develop():
    source = json.loads((HERE.parent / "graft_search/child.json").read_text())
    before = source["before"]
    history = before["inputs"]
    cells = {a: ["pick", "seen", "~"+b, "old"] for a, b in zip(history, history[1:])}
    cells[history[-1]] = ["pick", "seen", ["parity", "~door", "miss"], "old"]
    cells.update(before["cells"])
    aliases = dict(zip(source["after"]["inputs"][:3], before["outputs"], strict=True))

    def connect(tree):
        if isinstance(tree, str):
            return aliases.get(tree, tree)
        op, *args = tree
        return [op, *map(connect, args)]

    cells["door"] = connect(source["after"]["cells"]["door"])
    return dict(inputs=PINS, gates=source["gates"], cells=cells, case=source["case"])


def grow(gene):
    program = network(gene["cells"], gene["inputs"], gene["gates"])
    start, step, _ = transition(program, gene["inputs"])
    names = list(program["outputs"])
    buy, door = map(names.index, ("buy", "door"))
    slots = list(map(names.index, "abcde"))

    def turn(state, feedback, ask, pulse, missing):
        pins = (int(feedback is not None), feedback or 0)
        # Preview from immutable state. Only the second pass commits.
        _, preview = step(state, pins + (0, 0))
        pay = int(preview[buy])
        answer = ask() if pay else missing
        state, out = step(state, pins + (answer, pulse()))
        assert pay == int(out[buy])
        return state, pay, int(out[door]), tuple(int(out[i]) for i in slots)

    delayed = [src for _, _, args in prepare(program, [])[2] for src, d, _ in args if d]
    action = program["outputs"]["door"][0]
    assert delayed.count(action) == 1
    return start, turn, len(program["steps"]), delayed.index(action)


def trial():
    from .study import SENDERS, run
    gene = json.loads(GENE.read_text())
    assert gene == develop()
    start, turn, cost, slot = grow(gene)
    def lesion(state, *args):
        erased = state[:slot] + (start[slot],) + state[slot+1:]
        return turn(erased, *args)

    print("steps per pass", cost, "delayed operands", len(start))

    def prime(initial, advance, history):
        # Five practice outcomes through the normal port. No setter for the register.
        state, feedback = initial, None
        for bit in history:
            state, _, action, _ = advance(state, feedback, lambda: 1, lambda: 1, 0)
            feedback = action ^ bit
        return state, feedback

    case = gene["case"]
    assert case["ports"] == "xyzwv"
    tested = set()

    def play(advance, seed, schedule, pad, paid=False):
        state, feedback = seed
        for sender, truth in schedule:
            events = []
            state, buy, action, h = advance(
                state, feedback, lambda: events.append("ask") or sender[1],
                lambda: events.append("pulse") or sender[truth], pad)
            assert events == ["ask"]*buy + ["pulse"]
            feedback = action ^ truth if buy or not paid else None
            if advance is turn:
                row = [sender[truth], sender[1] if buy else pad, min(h), max(h), buy]
                if row == case["row"]:
                    assert action == case["answer"]
                    tested.add(tuple(h))
            yield buy, action, h

    cases = list(product(SENDERS, range(2)))
    totals = Counter()
    for history in product(range(2), repeat=5):
        original = prime(start, turn, history)
        # Cut after practice using the same previous action and history.
        for schedule in product(cases, repeat=2):
            expected = [(r["buy"], r["action"], r["history"]) for r in run("label", history, schedule)]
            paid = [(r["buy"], r["action"], r["history"]) for r in run("paid", history, schedule)]
            assert list(play(turn, original, schedule, 0, True)) == paid
            for pad in (0, 1):
                assert list(play(turn, original, schedule, pad)) == expected
            totals["episodes"] += 1
            broken = list(play(lesion, original, schedule, 0))
            totals["cut"] += any(a[:2] != b[:2] for a, b in zip(broken, expected))

    rng = Random(1139)
    fresh = [rng.choice(cases) for _ in range(257)]
    labels = run("label", (0,)*5, fresh)
    expected = [(r["buy"], r["action"], r["history"]) for r in labels]
    for pad in (0, 1):
        assert list(play(turn, (start, None), fresh, pad)) == expected
    assert totals == Counter(episodes=512, cut=165) and tested
    print(totals, "long", len(fresh))


if __name__ == "__main__":
    trial()
