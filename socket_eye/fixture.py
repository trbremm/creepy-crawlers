"""Run node socket_eye/probe.mjs from project root, Python 3 and Node 22."""
from dataclasses import replace
from itertools import product
import json

from symbiont import core


def fixture():
    host = core.HOSTS["A"]
    reader, _ = core.teach(host)
    genes = [core.calibrate(h, reader)[0] for h in core.HOSTS.values()]

    def rows(gene, target, private):
        board = core.grow(gene)
        runs = [core.exchange(host, board, p, target, private, 3)
                for p in product((0, 1), repeat=2)]
        costs = {r["steps"] for r in runs}
        assert len(costs) == 1
        return dict(bits="".join(str(r["decision"]) for r in runs), steps=costs.pop())

    for target, private in product((0, 1), repeat=2):
        # Supplied hypotheses. No observed test-device output enters this bank.
        bank = [rows(g, target, private) for g in genes]
        bank += [rows(replace(g, retention=False), target, private) for g in genes]
        tests = []
        for name, g in zip(core.HOSTS, genes, strict=True):
            for mode, variant in [
                ("intact", g), ("cold", replace(g, retention=False)),
                ("left", replace(g, reader="left")), ("right", replace(g, reader="right")),
                ("restored", replace(replace(g, retention=False), retention=True))
            ]:
                tests.append(dict(adapter=name, mode=mode,
                                  here=rows(variant, target, private),
                                  other=rows(variant, 1-target, private)))
        yield dict(target=target, private=private, bank=bank, tests=tests)


if __name__ == "__main__":
    print(json.dumps(list(fixture())))
