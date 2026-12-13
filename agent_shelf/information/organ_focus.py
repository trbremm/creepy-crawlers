"""Separate confirmation. Only the external choice of A changed."""
import json
import sys
from pathlib import Path
import organ as o

NAMES = [tuple(s) for s in "ghi klm rst uvx pqz jnf".split()] + [
    tuple(s.split("/")) for s in ("foxglove/rose/lily rain/snow/wind tea/milk/jam "
                                  "rock/paper/scissors north/east/west blick/toma/kiki").split()]
TRIAL = o.ORGAN / "confirmation"


def fixed(prompt, a):
    first, rest = prompt.split("\n", 1)
    return first.rsplit(" ", 1)[0] + f" {a}\n" + rest


def read_middle(prompt, score, tree, a=1):
    """score takes one prompt and returns the logit of 1 minus that of 0."""
    worlds = o.branches(fixed(prompt, a), "pair")
    responses = [score(w) for w in worlds]
    return o.decode(tree, o.sense(responses, "pair"))


def check(folder):
    bank = o.archive(folder / "raw.json")
    trees = json.loads((o.ORGAN / "frozen.json").read_text())
    assert list(bank) == [o.scene(n, x) for n in NAMES for x in o.CUBE]
    print("Predicted B for 0 then 1. Columns A=0, A=1, mean, then both C effects at A=1")
    totals = [[0, 0] for _ in range(3)]
    for n in NAMES:
        outputs = []
        for j in range(3):
            values = {}
            for x in o.CUBE:
                p = o.scene(n, x)
                bit = (read_middle(p, bank.__getitem__, trees["pair"], j) if j < 2
                       else o.run(bank, trees, p, "mean"))
                assert values.setdefault(x[1], bit) == bit
            bits = [values[0], values[1]]
            totals[j][0] += (bits[0] == 0) + (bits[1] == 1)
            totals[j][1] += bits == [0, 1]
            outputs.append("".join(map(str, bits)))
        diffs = [bank[o.scene(n, (1,b,1))] - bank[o.scene(n, (1,b,0))] for b in (0,1)]
        print("/".join(n), *outputs, *[round(v, 4) for v in diffs])
    print("hits /24 and perfect /12", totals)
    return totals


if __name__ == "__main__":
    if sys.argv[1:2] == ["collect"]:
        from single import infer
        assert json.loads((o.ORGAN / "frozen.json").read_text()) == o.train()
        infer([o.scene(n, x) for n in NAMES for x in o.CUBE],
              Path(sys.argv[2]) if len(sys.argv) > 2 else TRIAL)
    else:
        check(Path(sys.argv[1]) if len(sys.argv) > 1 else TRIAL)
