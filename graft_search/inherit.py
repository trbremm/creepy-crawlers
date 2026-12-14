"""Run python -m graft_search.inherit. The selector and judge stay outside the child."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from babel_listener.listen import FILE, compile_block
from .study import PINS, ask, candidates, observe, schedule

CHILD = Path(__file__).with_name("child.json")
NAMES = dict(zip(PINS, ("pulse", "reply", "high", "low", "buy")))
RUN = """
from babel_listener.listen import grow
from pathlib import Path
from itertools import product
import sys, json
results = []
for pad in (0, 1):
    listen, cost = grow(Path(sys.argv[1]), missing=pad)
    for h,s,d in product(product(range(2),repeat=5), ((1,0),(1,1)), range(2)):
        events = []
        buy, action = listen(h, lambda: events.append('ask') or s[1],
                              lambda: events.append('pulse') or s[d])
        assert events == ['ask']*buy + ['pulse']
        results.append([buy, action])
assert not {'colony','graft_search','babel_price','babel','librarian'} & set(sys.modules)
print(json.dumps([cost,results]))
"""


def lower(tree, parent):
    dna = json.loads(json.dumps(parent))
    dna.pop("case", None)

    def translate(node):
        if isinstance(node, str):
            return NAMES[node]
        bits, *args = node
        key = "g_" + bits
        dna["gates"][key] = bits
        return [key, *map(translate, args)]

    dna["after"]["cells"] = {"door": translate(tree)}
    return dna


def replay(path):
    return json.loads(subprocess.check_output([sys.executable, "-S", "-c", RUN, str(path)]))


def trial():
    examples, judge = schedule()
    observed = {a: judge(a) for a, _ in examples}
    library = []
    for c in candidates():
        table, cost = observe(c["tree"])
        library.append((dict(c, steps=cost), table))

    def eligible(labels):
        return [(r, t) for r, t in library if all(t[x] == y for x, y in labels.items())]

    def cheapest(labels):
        return min(eligible(labels), key=lambda pair: pair[0]["steps"])[0]["tree"]

    fits = eligible(observed)
    witness = ask(fits, sorted({x[2:] for x in observed if not x[4]}))
    assert witness not in observed and witness in {b for _, b in examples}
    answer = judge(witness)
    child = lower(cheapest({**observed, witness: answer}), json.loads(FILE.read_text()))
    child["case"] = dict(ports=PINS, row=list(witness), answer=answer)
    # A new teacher supplies labels from its actual decoder, on the original schedule.
    read, _ = compile_block(child["after"], child["gates"])

    address = {name: PINS.index(pin) for pin, name in NAMES.items()}
    positions = [address[k] for k in child["after"]["inputs"]]

    def decode(row):
        return read(tuple(row[i] for i in positions))[0]

    inherited = {row: decode(row) for row in observed}
    case = json.loads(json.dumps(child["case"]))
    key = tuple(case["row"][case["ports"].index(k)] for k in PINS)
    assert decode(key) == case["answer"]
    kept = {**inherited, key: case["answer"]}
    wrong = {**inherited, key: 1-case["answer"]}
    assert len(eligible(inherited)) == 6 and len(eligible(kept)) == 4
    assert ask(eligible(kept), sorted({x[2:] for x in observed if not x[4]})) is None
    _, baseline = replay(FILE)
    assert len(baseline) == 256
    with TemporaryDirectory() as work:
        path = Path(work) / "genome.json"
        for name, dna, expected in [
            ("child", child, 0), ("dropped", lower(cheapest(inherited), child), 60),
            ("wrong", lower(cheapest(wrong), child), 60), ("kept", lower(cheapest(kept), child), 0)]:
            path.write_text(json.dumps(dna))
            cost, output = replay(path)
            assert all(x[0] == y[0] for x, y in zip(output, baseline, strict=True))
            diffs = [sum(x != y for x, y in zip(output[i:i+128], baseline[i:i+128]))
                     for i in (0,128)]
            print(name, cost, diffs)
            assert cost == [111, 16 if expected else 20] and diffs == [0, expected]
    return child


if __name__ == "__main__":
    dna = trial()
    if sys.argv[1:] == ["--write"]:
        CHILD.write_text(json.dumps(dna, indent=2)+"\n")
    assert dna == json.loads(CHILD.read_text())
