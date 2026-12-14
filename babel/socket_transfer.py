"""Use the compiled Babel adapter on each side of a Symbiont read."""
from collections import Counter
from itertools import product
import json
from pathlib import Path

from basis.language import compile_bit, run
from symbiont import core
from colony import consumer, study


def compare():
    word = json.loads(Path(__file__).with_name("word.json").read_text())
    program = compile_bit(word["adapter"], ["x"], word["language"])
    mirror = tuple(run(program, [(0,), (1,)]))
    assert mirror == (1, 0)
    tree = json.loads((Path(__file__).parents[1] / "colony/community.json").read_text())
    community = study.port(tree)
    assert consumer.check(community)
    # The third pin overrides a disagreement. The second selects polarity.
    def restrict(second, third):
        return tuple(community(bit, second, third) for bit in (0, 1))

    forced, straight, joined = restrict(0, 1), restrict(1, 0), restrict(0, 0)
    assert forced == (1, 1) and straight == (0, 1) and joined == mirror
    # Lower the inherited unary Babel expression into the existing Colony tree.
    name, pin = word["adapter"]
    assert pin == "x"
    output, (old, child), override = tree
    assert old == word["language"][name]
    rebuilt = [output, [word["language"][name], child], override]
    assert consumer.check(study.port(rebuilt))
    print("community steps", len(study.compile_tree(tree)["steps"]), "adapter steps", len(program["steps"]))
    count = Counter()
    for name, host in core.HOSTS.items():
        gene, _ = core.teach(host)
        fitted, _ = core.calibrate(host, gene)
        plain, native = core.grow(gene), core.grow(fitted)
        for a, b, target, private, gap in product(range(2), range(2), range(2), range(2), (0, 3, 32)):
            pair = a, b
            expected = pair[target] ^ private
            raw = host.request(target)

            def read(address, payload, ask=1, adapter=mirror):
                q = adapter[raw] if address else raw
                out = core.run(plain, pair, q, gap, ask)
                if not out["send"]:
                    return None
                return adapter[out["reply"]] if payload else out["reply"]

            x, y = fitted.request_flip, fitted.reply_flip
            base = read(False, False)
            bypass = read(x, y, adapter=forced)
            assert read(x, y, adapter=straight) == base
            delegated = read(x, y, adapter=joined)
            misplaced = read(y, x)
            wired = read(x, y)
            reference = core.exchange(host, native, pair, target, private, gap)
            assert read(x, y, 0) is None
            assert delegated == wired == reference["wire"] and host.decide(wired, private) == expected
            assert read(not x, not y) == (wired if a != b else 1 - wired)
            assert read(not x, y) == (wired if a == b else 1 - wired)
            assert read(x, not y) != wired
            assert read(x, y) == wired
            for label, reply in (("pass", bypass), ("plain", base), ("swapped", misplaced), ("wired", wired)):
                count[name, label, a == b] += int(host.decide(reply, private) == expected)
    for name in core.HOSTS:
        print(name, {k: [count[name, k, equal] for equal in (False, True)]
                     for k in ("pass", "plain", "swapped", "wired")})


if __name__ == "__main__":
    compare()
