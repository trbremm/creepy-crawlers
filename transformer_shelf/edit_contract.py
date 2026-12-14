"""Run python -m transformer_shelf.edit_contract from the repository root."""
from itertools import product

import torch

from volumes.memory_classes import distinguish, refine
from .channel import WORLD, QUESTIONS, answers
from .packet import CODES, Packet


def graph(writes):
    """One event per tick. Only a query produces an answer."""
    edges = {}
    for x in WORLD:
        moves = edges[x] = {q: (y, x) for q, y in zip(QUESTIONS[3:], answers(x)[3:])}
        for i, lane in enumerate("ABC"):
            moves["flip " + lane] = (None, x[:i] + (1-x[i],) + x[i+1:])
        for i, value in writes:
            moves[f"set {'ABC'[i]}={value}"] = (None, x[:i] + (value,) + x[i+1:])
    return edges


def compile_updates(wire):
    """Factor full change masks through their effect on the stored packet."""
    table = {}
    for mask in WORLD:
        action = {}
        for x in WORLD:
            after = tuple(a ^ b for a, b in zip(x, mask))
            if action.setdefault(wire[x], wire[after]) != wire[after]:
                raise ValueError("An edit needs more than the packet")
        table[mask] = tuple(action[i] for i in range(4))
    return table


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    part = Packet("relations")
    bits = part.send(torch.tensor(WORLD))
    wire = dict(zip(WORLD, (2*bits[:, 0] + bits[:, 1]).tolist()))
    assert list(wire.values()) == CODES["relations"]
    for writes, expected in [([], 4), ([(0, 0)], 8), (list(product(range(3), range(2))), 8)]:
        edges = graph(writes)
        classes = refine(edges)
        valid = [name for name, code in CODES.items()
                 if all(a != b or classes[x] == classes[y]
                        for x, a in zip(WORLD, code) for y, b in zip(WORLD, code))]
        trace = distinguish(edges, WORLD[0], WORLD[-1])
        print(len(writes), "sets:", len(set(classes.values())), "classes, safe codes:", valid,
              "000 vs 111:", trace)
        assert len(set(classes.values())) == expected
        assert valid == ([] if writes else ["relations"])
        assert trace == (("set A=0", "AB") if writes else None)

    table = compile_updates(wire)
    # A writer with the old value can report just the addressed bit's change.
    cases = []
    for x, i, v in product(WORLD, range(3), range(2)):
        mask = tuple(int(j == i and x[i] != v) for j in range(3))
        cases.append((table[mask][wire[x]], x[:i] + (v,) + x[i+1:]))
    # For coupled updates the writer can instead send the index of the action.
    actions = sorted(set(table.values()))
    assert len(actions) == 4
    for x, mask in product(WORLD, WORLD):
        index = actions.index(table[mask])
        cases.append((actions[index][wire[x]], tuple(a ^ b for a, b in zip(x, mask))))
    packets = torch.tensor([divmod(m, 2) for m, _ in cases])
    for i, q in enumerate(QUESTIONS[3:], 3):
        got = part.receive(packets, q).tolist()
        assert got == [answers(y)[i] for _, y in cases]
    print("Frozen receiver passed 48 single writes and 64 masks across states x 3 queries")
    print("Distinct packet updates (old packet 00,01,10,11):", actions)
    outcomes = [table[a, 1, c][wire[0, 1, 0]] for a, c in product(range(2), repeat=2)]
    assert len(set(outcomes)) == 4
    print("010, B changed to 0, co-changes none/C/A/both:", [f"{m:02b}" for m in outcomes])


if __name__ == "__main__":
    main()
