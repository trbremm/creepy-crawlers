"""ABC-only school and replay. The model is needed only for collect."""
from itertools import product
from pathlib import Path
import json
import sys

HOME = Path(__file__).resolve().parent
ORGAN = HOME / "organ1"
ABC = tuple("ABC")
TEST = [tuple(s) for s in "XYZ PQR LMN UVW JDK FHS".split()] + [
    tuple(s.split("/")) for s in ("red/green/blue cat/dog/fox oak/elm/ash "
                                  "left/middle/right sun/moon/star dax/wug/zup").split()]
CONTROL = [TEST[0], TEST[6]]
CUBE = list(product((0, 1), repeat=3))
MODES = ("single", "pair", "four", "mean")


def scene(names, bits, target=1):
    return "".join(f">>> {n} = {v}\n" for n, v in zip(names, bits)) + f">>> print({names[target]})\n"


def experiments():
    for names in [ABC, *TEST]:
        yield names, 1
    for names in CONTROL:
        yield names, 0


def prompts():
    return [scene(n, x, t) for n, t in experiments() for x in CUBE]


def branches(prompt, mode):
    """External actuator. Replace only outer values, never parse the middle line."""
    if mode == "single":
        return [prompt]
    lines = prompt.splitlines(keepends=True)
    out = []
    for a in ((0, 1) if mode in ("four", "mean") else (None,)):
        if a is not None:
            lines[0] = lines[0].rsplit(" ", 1)[0] + f" {a}\n"
        for c in (0, 1):
            lines[2] = lines[2].rsplit(" ", 1)[0] + f" {c}\n"
            out.append("".join(lines))
    return out


def sense(responses, mode):
    """Only numeric Smol responses cross this port, ordered by intervention."""
    if mode == "single":
        return responses
    low = sum(responses[::2]) * 2 / len(responses)
    high = sum(responses[1::2]) * 2 / len(responses)
    mean = (high + low) / 2
    return [mean] if mode == "mean" else [high - low, mean]


def grow(rows):
    def loss(group):
        ones = sum(y for _, y in group)
        return 2 * ones * (len(group) - ones) / len(group)
    if loss(rows) == 0:
        return rows[0][1]
    choices = []
    for i in range(len(rows[0][0])):
        values = sorted({x[i] for x, _ in rows})
        for l, r in zip(values, values[1:]):
            cut = (l + r) / 2
            left = [(x, y) for x, y in rows if x[i] < cut]
            right = [(x, y) for x, y in rows if x[i] >= cut]
            choices.append((loss(left) + loss(right), i, cut, left, right))
    _, i, cut, left, right = min(choices)
    return [i, cut, grow(left), grow(right)]


def decode(tree, x):
    while isinstance(tree, list):
        i, cut, low, high = tree
        tree = low if x[i] < cut else high
    return tree


def archive(path):
    data = json.loads(path.read_text())
    assert data["model"] == "SmolLM2-135M"
    return {r["prompt"]: r["logit"] for r in data["records"]}


def train():
    bank = archive(HOME / "single1/raw.json")
    trees = {}
    for mode in MODES:
        cases = {}
        for x in CUBE:
            bundle = tuple(branches(scene(ABC, x), mode))
            assert cases.setdefault(bundle, x[1]) == x[1]
        rows = [(sense([bank[p] for p in bundle], mode), y) for bundle, y in cases.items()]
        trees[mode] = grow(rows)
        assert all(decode(trees[mode], x) == y for x, y in rows)
    return trees


def collect(folder):
    assert json.loads((ORGAN / "frozen.json").read_text()) == train()
    from single import infer
    infer(prompts(), folder)


def run(bank, trees, prompt, mode, swap=False):
    if mode == "digit":
        return int(bank[prompt] > 0)
    scores = [bank[p] for p in branches(prompt, mode)]
    if swap:
        scores = [scores[i ^ 1] for i in range(len(scores))]
    return decode(trees[mode], sense(scores, mode))


def replay(folder):
    trees = json.loads((ORGAN / "frozen.json").read_text())
    bank = archive(folder / "raw.json")
    assert len(bank) == 120 and list(bank) == prompts()
    arms = ["digit", *MODES, "pair-swap", "four-swap"]
    totals = {k: [0, 0, 0] for k in arms}
    print("B hits /8", *arms, " C effect at B=0,1 by A")
    for names, target in experiments():
        ps = [scene(names, x, target) for x in CUBE]
        label = "/".join(names)
        hits = []
        for arm in arms:
            mode = arm.split("-")[0]
            bits = [run(bank, trees, p, mode, arm.endswith("-swap")) for p in ps]
            ok = [y == x[1] for x, y in zip(CUBE, bits)]
            complete = sum(ok[i] and ok[i+2] for i in (0, 1, 4, 5))
            hits.append(sum(ok))
            if target == 0:
                if arm in ("pair", "four"):
                    print(label, "print first", arm, "on A!=B follows B /4",
                          sum(v for v, (a,b,c) in zip(ok, CUBE) if a != b))
            elif names != ABC:
                totals[arm] = [s + v for s, v in zip(totals[arm],
                                                      (sum(ok), complete, all(ok)))]
        d = [bank[ps[i+1]] - bank[ps[i]] for i in (0, 2, 4, 6)]
        print(label, names[target], *hits, " ", *[round(v, 3) for v in d])
        if target == 1 and names != ABC:
            yield d
    print("test hits/96 complete flips/48 perfect/12", totals)


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        ORGAN.mkdir()
        with (ORGAN / "frozen.json").open("x") as f:
            json.dump(train(), f, indent=2)
    elif sys.argv[1:2] == ["collect"]:
        collect(Path(sys.argv[2]) if len(sys.argv) > 2 else ORGAN / "trial")
    else:
        ds = list(replay(Path(sys.argv[1]) if len(sys.argv) > 1 else ORGAN / "trial"))
        print("B=1 larger C effect, pair /24", sum(d[i+1] > d[i] for d in ds for i in (0, 2)),
              "four /12", sum(d[1]+d[3] > d[0]+d[2] for d in ds))
