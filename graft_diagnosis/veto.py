"""Run python -B -m graft_diagnosis.veto. Reuse the frozen binary comparator."""
import json
from .replay import GRID, MENU, SEEDS, HERE, subject, question, g
from scavenger.grow import compiled


def main():
    record = json.loads((HERE / "evidence.json").read_text())
    first, = record["hidden_seed"]["indices"]
    worlds = [subject(seed) for seed in SEEDS]
    nominal = [(label, ask(GRID, shift)) for ask in worlds for label, shift in MENU.items()]
    aliases = [ask(GRID, (2, 0)) for ask in worlds]
    gene = json.loads((HERE.parent / "scavenger/v1.json").read_text())["frozen"]["pair"]
    split = compiled(gene)
    # Cache the complete word comparison table. Word order and reduction are external.
    mismatch = {(a, b): any(split[i >> k & 1, j >> k & 1] for k in range(3))
                for i, a in enumerate(g.NAMES) for j, b in enumerate(g.NAMES)}
    assert all(v == (a != b) for (a, b), v in mismatch.items())

    def decode(a, b, q, cut=False):
        candidates = {name for name, known in nominal if known[first] == a
                      and (cut or not mismatch[b, known[q]])}
        assert len(candidates) <= 1
        return next(iter(candidates), None)

    def read(row, q, cut=False):
        return decode(row[first], row[q], q, cut)

    assert [read(row, first) for row in aliases] == ["outer", "outer", "intact"]
    scores = [sum(read(row, q) is None for row in aliases) for q in range(len(GRID))]
    second = scores.index(max(scores))
    assert (first, second, scores.count(3)) == (437, 4, 215)
    print(first, second, question(second), "perfect", scores.count(3), "of", len(GRID))
    for cut in (False, True, False):
        assert all(read(row, second, cut) == name for name, row in nominal)
        verdicts = [read(row, second, cut) for row in aliases]
        assert verdicts == (["outer", "outer", "intact"] if cut else [None] * 3)
        print("cut", cut, verdicts)

    # The only calibration outside the original menu was inner +2.
    accepted = []
    for shift in [(0, 2)] + [(n, 0) for n in range(3, 8)] + [(0, n) for n in range(3, 8)]:
        answers = [decode(*ask(GRID[[first, second]], shift), second) for ask in worlds]
        accepted.extend(v for v in answers if v is not None)
        print(shift, answers)
    assert len(accepted) == 8


if __name__ == "__main__":
    main()
