"""Fractal in Gestalt. Read four nested Colony members through one shared reply."""
import json
import runpy
import tempfile
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
echo = runpy.run_path(str(ROOT / "spawn/local/gestalt-001/replay.py"))
addresses = echo["BITS"]
names = echo["NAMES"]


def collective(tree, quartet, outer):
    # Reuse Gestalt's pair twice. Shift the second pair's entire input history.
    left = echo["build"](tree, quartet[:2], True)
    right = echo["build"](tree, quartet[2:], True)
    cells = left["cells"]
    first = cells.pop("reply")
    cells.clear()
    taps = [list("abc")]
    for layer in ("pqr", "stu", "vwx")[:outer + 1]:
        assert len(set(layer)) == 3 and not set(layer).intersection(cells)
        cells.update(zip(layer, taps[-1]))
        taps.append(["~" + pin for pin in layer])
    mapping = dict(zip(taps[0] + taps[1], taps[outer] + taps[outer + 1]))

    def substitute(term, replacements):
        if isinstance(term, list):
            return [term[0], *(substitute(child, replacements) for child in term[1:])]
        return replacements.get(term, term)

    second = substitute(right["cells"]["reply"], mapping)
    # The same Colony tree acts as comparator with its third input grounded.
    def join(t):
        if isinstance(t, str):
            return dict(x=first, y=second, z=0)[t]
        return ["t" + t[0], *map(join, t[1:])]
    cells["reply"] = join(tree)
    return left


def run(root):
    from basis.language import network
    from volumes.memory_classes import transition
    tree = json.loads((root / "colony/community.json").read_text())
    signatures = {tuple(echo["ref"](name, i) for i in range(8)): name for name in names}
    assert len(signatures) == 4
    for outer in (1, 2):
        seen = {}
        decoded = 0
        collision = None
        for quartet in product(names, repeat=4):
            code = collective(tree, quartet, outer)
            board = network(code["cells"], code["inputs"], code["basis"])
            state, step, _ = transition(board, "abc")
            reply = list(board["outputs"]).index("reply")
            trace = []
            for i in range(8):
                for address in (i, 0, 0, 0):
                    state, outputs = step(state, addresses[address])
                    trace.append(int(outputs[reply]))
            key = tuple(trace)
            if key in seen and collision is None:
                collision = (seen[key], quartet, "".join(map(str, key)))
            seen.setdefault(key, quartet)
            recovered = tuple(signatures.get(key[k::4]) for k in range(4))
            decoded += recovered == quartet
        print("outer delay", outer, "distinct", len(seen), "decoded", decoded, "of 256")
        if collision:
            print("first collision", collision)
        if outer == 1:
            assert collision and len(seen) < 256
        else:
            assert len(seen) == decoded == 256


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        echo["setup"](Path(folder))
        run(Path(folder))

