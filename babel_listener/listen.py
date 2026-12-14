"""Load only the inherited genome and existing compiler. No price oracle here."""
import json
from pathlib import Path

from basis.language import network
from volumes.memory_classes import transition

FILE = Path(__file__).with_name("genome.json")


def compile_block(block, gates):
    p = network(block["cells"], block["inputs"], gates)
    start, step, _ = transition(p, block["inputs"])
    assert start == ()
    slots = [list(p["outputs"]).index(k) for k in block["outputs"]]

    def read(row):
        if len(row) != len(block["inputs"]) or any(type(x) is not int or x not in (0, 1) for x in row):
            raise ValueError("one bit per named input")
        _, signals = step(start, row)
        return tuple(int(signals[k]) for k in slots)

    return read, len(p["steps"])


def grow(path=FILE, *, missing=0):
    gene = json.loads(path.read_text())
    authorize, cost1 = compile_block(gene["before"], gene["gates"])
    decode, cost2 = compile_block(gene["after"], gene["gates"])

    def listen(history, ask, pulse):
        buy, low, high = authorize(history)
        # The environment services purchases before delivering the door's pulse.
        reply = ask() if buy else missing
        action, = decode((buy, low, high, reply, pulse()))
        return buy, action

    return listen, (cost1, cost2)


if __name__ == "__main__":
    listener, costs = grow()

    def unpaid():
        raise AssertionError("an unpaid reply was read")

    assert listener((1,)*5, unpaid, lambda: 1) == (0, 1)
    assert listener((0,)*5, unpaid, lambda: 0) == (0, 0)
    for reply in (0, 1):
        assert listener((0, 0, 1, 1, 1), lambda: reply, lambda: 1) == (1, reply)
    print("before and after steps", costs)
