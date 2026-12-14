"""Run python -S -m label_feedback.stages. Partition a compiled scalar schedule."""
import json
from itertools import product
from random import Random

from basis.language import network
from volumes.engine import Runner, prepare, value_as
from .memory import GENE, grow


def partition(program, decision, late):
    """Return the two ordered slices. Delayed late inputs are legal."""
    width, depth, steps, _, outputs = prepare(program, [])
    inputs = program["inputs"]
    late = set(late)
    if not late <= inputs.keys():
        raise ValueError("unknown delayed input")
    buy = program["outputs"][decision][0]
    required = {buy}
    for dest, _, args in reversed(steps):
        if dest in required:
            required.update(src for src, delay, _ in args if src >= 0 and not delay)
    if any(inputs[k][0] in required for k in late):
        raise ValueError("decision uses a current late input")
    first = [s for s in steps if s[0] in required]
    last = [s for s in steps if s[0] not in required]
    return first, last


def split(program, decision, late):
    width, depth, _, _, outputs = prepare(program, [])
    inputs = program["inputs"]
    late = set(late)
    buy = program["outputs"][decision][0]
    first, last = partition(program, decision, late)
    left = Runner(width, depth, first, [buy])
    right = Runner(width, depth, last, outputs)
    # Both slices share one tick and the previous tick's values in the same ring.
    right.states = left.states

    def values(row, keys):
        if row.keys() != keys:
            raise ValueError("incomplete or misplaced inputs")
        return [(inputs[k][0], value_as(v, inputs[k][1])) for k, v in row.items()]

    def step(early, provide):
        if left.tick != right.tick:
            raise RuntimeError("interrupted tick, restart the board")
        choice, = left.step(values(early, inputs.keys()-late), encode_output=False)
        out = right.step(values(provide(choice), late), encode_output=False)
        return dict(zip(program["outputs"], out, strict=True))

    return step, (len(first), len(last))


def test():
    # A decision may read yesterday's answer, never today's.
    for source in ("~answer", "answer"):
        program = network(dict(answer="x", buy=source), ["x"], {})
        if source == "answer":
            try:
                split(program, "buy", ["x"])
            except ValueError as exc:
                assert "current late" in str(exc)
            else:
                raise AssertionError("current answer leak")
        else:
            step, _ = split(program, "buy", ["x"])
            assert [step({}, lambda b: {"x": x})["buy"] for x in (1, 0, 0)] == [0, 1, 0]
            # Cold resets discard both slices of the shared history.
            cuts = [split(program, "buy", ["x"])[0]({}, lambda b: {"x": x})["buy"]
                    for x in (1, 0, 0)]
            assert cuts == [0, 0, 0]

    dna = json.loads(GENE.read_text())
    program = network(dna["cells"], dna["inputs"], dna["gates"])
    start, preview, cost, _ = grow(dna)
    assert cost == 181
    cases = list(product((None, 0, 1), (0, 1), (0, 1)))
    for pad in (0, 1):
        rng = Random(1142)
        turn, sizes = split(program, "buy", {"reply", "pulse"})
        assert sizes == (144, 37) and sum(sizes) == cost
        state = start
        purchases = 0
        for feedback, answer, pulse in cases + [rng.choice(cases) for _ in range(500)]:
            state, buy, action, history = preview(state, feedback, lambda: answer, lambda: pulse, pad)
            events = []

            def supply(choice):
                if choice:
                    events.append("ask")
                return dict(reply=answer if choice else pad, pulse=pulse)

            row = turn(dict(seen=int(feedback is not None), miss=feedback or 0), supply)
            assert (row["buy"], row["door"], tuple(row[k] for k in "abcde")) == (buy, action, history)
            assert events == ["ask"] * buy
            purchases += buy
        assert purchases == 247
        print(pad, sizes, "purchases", purchases)


if __name__ == "__main__":
    test()
