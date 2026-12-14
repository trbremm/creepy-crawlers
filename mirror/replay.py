"""Compare Fractal's public bit with a flat join on the same histories."""
import json
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from fractal.gestalt import addresses, collective, echo, names


def compare(tree, delays):
    from basis.language import network
    from volumes.memory_classes import transition

    width = len(delays)
    signatures = {tuple(echo["ref"](name, i) for i in range(8)): name for name in names}
    queries = [i if slot == 0 else 0 for i in range(8) for slot in range(width)]

    def read(trace):
        return tuple(signatures.get(tuple(trace[k::width])) for k in range(width))

    same = nested_ok = flat_ok = 0
    first = None
    for group in product(names, repeat=width):
        code = (echo["build"](tree, group, True) if width == 2
                else collective(tree, group, delays[2]))
        board = network(code["cells"], code["inputs"], code["basis"])
        state, step, _ = transition(board, "abc")
        reply = list(board["outputs"]).index("reply")
        nested, flat = [], []
        for tick, question in enumerate(queries):
            state, outputs = step(state, addresses[question])
            nested.append(int(outputs[reply]))
            leaves = [echo["ref"](name, queries[tick-d] if tick >= d else 0)
                      for name, d in zip(group, delays)]
            flat.append(int(all(leaves)))
            if first is None and flat[-1] != nested[-1]:
                first = group, tick, leaves, nested[-1], flat[-1]
        same += nested == flat
        nested_ok += read(nested) == group
        flat_ok += read(flat) == group
    print(f"{delays} | {len(queries)} ticks | {len(names)**width} groups | "
          f"{same} identical traces | recovered nested {nested_ok}, flat {flat_ok}")
    if first:
        print("First difference (members, tick, leaves, nested, flat)", first)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        root = Path(folder)
        echo["setup"](root)
        rule = json.loads((root / "colony/community.json").read_text())
        for offsets in [(0, 1), (0, 1, 2, 3), (0, 1, 1, 2)]:
            compare(rule, offsets)
