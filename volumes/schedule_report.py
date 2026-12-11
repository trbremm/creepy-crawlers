"""Report deployment parallelism in the pruned same-tick schedule."""

import argparse
import json
import math
from pathlib import Path

from engine import Compiler, require


def analyze(program, costs=None):
    """Find ready groups and a longest weighted path through one complete tick."""
    names = program["names"]
    levels, nodes = [], {}
    finishes, depths, parent = {}, {}, {}
    work = 0
    for dest, op, args in program["steps"]:
        # History and external inputs are available at tick entry.
        deps = list(dict.fromkeys(slot for slot, delay, _ in args if delay == 0 and slot in finishes))
        depth = max((depths[slot] + 1 for slot in deps), default=0)
        if depth == len(levels):
            levels.append([])
        levels[depth].append(names[dest])
        depths[dest] = depth
        previous = max(deps, key=finishes.get, default=None)
        parent[dest] = previous
        duration = 1
        if costs is not None:
            duration = costs.get(names[dest], costs.get(op))
            require(type(duration) in (float, int) and math.isfinite(duration) and duration > 0,
                    f"Supply a finite positive cost in ns for {names[dest]} ({op})")
        finishes[dest] = finishes.get(previous, 0) + duration
        work += duration
        nodes[names[dest]] = dict(op=op, predecessors=[names[s] for s in deps], cost=duration)
    last = max(finishes, key=finishes.get, default=None)
    span = finishes.get(last, 0)
    path = []
    while last is not None:
        path.append(names[last])
        last = parent[last]
    return dict(unit="operations" if costs is None else "ns", levels=levels, nodes=nodes,
                serial_work=work, critical_path_cost=span, critical_path=path[::-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", type=Path)
    parser.add_argument("--costs", type=Path, help="JSON object of measured nanoseconds by operation or node path")
    args = parser.parse_args()
    try:
        spec = json.loads(args.descriptor.read_text(encoding="utf-8"))
        costs = None
        if args.costs:
            costs = json.loads(args.costs.read_text(encoding="utf-8"))
            require(isinstance(costs, dict), "Expected a JSON object of costs")
        cases = []
        if "part" in spec:
            from field_board import compile_board
            cases.append(dict(name=spec["entry"], **analyze(compile_board(spec)["program"], costs)))
        else:
            compiler = Compiler(spec)
            for case in spec["cases"]:
                program = compiler.build(case.get("parameters"), prune_dead=True)
                cases.append(dict(name=case["name"], **analyze(program, costs)))
        print(json.dumps(dict(cases=cases), indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
