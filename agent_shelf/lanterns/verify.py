"""Exhaustive role checks. Only run on inspected Python drafts."""
from itertools import product
from pathlib import Path
import ferry

ORIGINAL = Path(__file__).parent / "drafts" / "20261212-140428"


def load(path):
    source = path.read_text(encoding="utf-8").strip() if isinstance(path, Path) else path
    fence = chr(96)*3
    if fence in source:
        source = source.split(fence)[1].removeprefix("python")
    ns = {"strike": ferry.strike}
    exec(compile(source, str(path), "exec"), ns)
    return ns


def distances(n):
    masks = [(1 << i) | (1 << ((i-1)%n)) | (1 << ((i+1)%n)) for i in range(n)]
    best = {}
    for subset in product(range(2), repeat=n):
        x = 0
        for used, mask in zip(subset, masks):
            if used:
                x ^= mask
        best[x] = min(sum(subset), best.get(x, n+1))
    return best


def checks(role, path, sizes=range(4, 10)):
    ns = load(path)
    for n in sizes:
        best = distances(n)
        for board in product((False, True), repeat=n):
            for i in (range(n) if role == "mechanic" else [None]):
                case = str(board)
                try:
                    if role == "mechanic":
                        case += f", i={i}"
                        expected = ferry.strike(board, i)
                        got = ns["strike"](board, i)
                    elif role == "cartographer":
                        expected = ferry.draw(board)
                        got = ns["draw"](board)
                    else:
                        mask = sum(1 << j for j, v in enumerate(board) if not v)
                        length = best.get(mask)
                        expected = None if length is None else f"valid path of length {length}"
                        path_out = ns["solve"](board)
                        got = path_out
                        if isinstance(path_out, list):
                            b = board
                            for j in path_out:
                                if type(j) is not int or not 0 <= j < n:
                                    raise IndexError(j)
                                b = ferry.strike(b, j)
                            if all(b):
                                got = f"valid path of length {len(path_out)}"
                except Exception as error:
                    got = f"{type(error).__name__}: {error}"
                yield None if got == expected else f"board={case}\nExpected {expected!r}\nGot {got!r}"


def counterexample(role):
    return next(e for e in checks(role, ORIGINAL / (role + ".txt"), range(4, 7)) if e)


def score():
    from direct import BRIEFS, original
    from select_parts import MENU
    drafts = ORIGINAL.parent
    items = {}
    for role in BRIEFS:
        items["first "+role] = ORIGINAL / (role+".txt")
        for folder, arm in (("20261212-141634", "retry"), ("20261212-141711", "repair")):
            items[arm+" "+role] = drafts / folder / f"{arm}_{role}.txt"
    # Only the inspected expression is allowed to change in the original code.
    edge = (drafts / "meter1/edge.txt").read_text().strip()
    assert edge == "return (i + 1) % len(board)"
    items["edge mechanic"] = original("mechanic").replace("[i+1]", "[" + edge[7:] + "]")
    stable = {}
    for name, (_, options) in MENU.items():
        picks = []
        for i in range(2):
            choice = (drafts / "20261212-142100" / f"{name}{i}.txt").read_text()[0]
            picks.append(options[("ABC".index(choice)+i) % 3])
        if picks[0] == picks[1]:
            stable[name] = picks[0]
    assert stable == {"indices": "range(len(current))", "lit": "all(current)"}
    solver = original("guide").replace("range(4)", stable["indices"])
    items["menu guide"] = solver.replace("current == (True, True, True, True)", stable["lit"])
    for label, src in items.items():
        results = list(checks(label.split()[-1], src))
        print(label, results.count(None), "/", len(results))


if __name__ == "__main__":
    score()
