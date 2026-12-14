"""Two frozen routes and a late, hand-wired readout for one-hot shelves."""
import json
from pathlib import Path

from basis.language import compile_bit, run
from librarian.addresses import compile_controller, develop, pick
from librarian.grow import HERE, consumer, paths, save
from librarian.test import load, score

OUT = Path(__file__).parent
LABELS = "ABCD"


def genome():
    method = load()
    tree = 0
    for request, bit in zip("abcd", "wxyz"):
        tree = pick(request, bit, tree)
    return dict(index=develop(method), selector=tree, ports="abcdwxyz")


def index(cols, choose):
    head, tail = choose(cols)
    # Remove the whole second split, including duplicate or inverted lights.
    masked = [(0,) * 4 if x == cols[tail] or x == tuple(1-b for b in cols[tail])
              else x for x in cols]
    same, other = choose(masked)
    assert same == head and len({head, tail, other}) == 3
    assert all(sum(cols[i]) == 1 for i in (head, tail, other))
    return ((head, tail), (head, other))


def replay(cols, choose, selector, gates):
    bank = index(cols, choose)
    report = {}
    for mode in ("disconnect", "connected", "wrong", "restore", "fixed_alt", "tails"):
        cases = {}
        for demand in "BD":
            signal = dict(disconnect="", wrong={"B": "D", "D": "B"}[demand]).get(mode, demand)
            bits = tuple(int(c == signal) for c in LABELS)
            alternate = next(run(selector, [bits + cols[bank[1][1]]]))
            prefix = bank[alternate]
            if mode == "fixed_alt":
                prefix = bank[1]
            if mode == "tails":
                prefix = (bank[0][1], bank[1][1])
            order = list(prefix) + [i for i in range(8) if i not in prefix]
            traces = paths(cols, order, gates)
            assert len(traces) == 4
            for truth, path in enumerate(traces):
                assert 1 <= len(path) <= 2 and truth in path[-1][2]
                assert tuple(step[0] for step in path) == prefix[:len(path)]
            wins = score(traces)
            assert sum(wins) == 2 and sum(map(len, traces)) == 7
            cases[demand] = dict(prefix=prefix, wins=wins, paths=traces)
        report[mode] = cases
    assert report["disconnect"]["B"] == report["disconnect"]["D"]
    assert report["connected"] == report["restore"]
    for mode, cases in report.items():
        hits = sum(case["wins"][LABELS.index(d)] for d, case in cases.items())
        print(mode, [case["wins"] for case in cases.values()], hits)
        assert hits == dict(disconnect=1, fixed_alt=1, wrong=0).get(mode, 2)
    return dict(columns=cols, bank=bank, trials=report)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions for replay")
    code = genome()
    assert code["index"] == json.loads((HERE / "controller.json").read_text())
    choose, cost = compile_controller(code["index"])
    selector = compile_bit(code["selector"], code["ports"], code["index"]["basis"])
    gates = consumer()
    _, raw, first, second, wins, cut = json.loads((HERE / "addresses.json").read_text())["witness"]
    cols = list(map(tuple, raw))
    witness = replay(cols, choose, selector, gates)
    assert witness["bank"] == (tuple(first), tuple(second))
    assert [witness["trials"]["connected"][d]["wins"] for d in "DB"] == [wins, cut]
    perm = [tuple(cols[i][j] for j in (2, 1, 0, 3)) for i in (3, 0, 6, 4, 1, 7, 2, 5)]
    fresh = replay(perm, choose, selector, gates)
    save(OUT / "trace.json", dict(index_steps=2*cost, selector_steps=len(selector["steps"]),
                                  selector=code["selector"], witness=witness, permutation=fresh))


if __name__ == "__main__":
    main()
