"""Stress Ego's price-two decision on the recorded binary Reviewer surfaces."""
import argparse
from itertools import permutations, product
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_shelf.prompt_ops.machine import REVIEW, program, run
from agent_shelf.prompt_ops.surfaces import CUBE, NAMES
from pandora.catalog import catalog
from pandora.ego import signals
from pandora.levels import volume_actions
from pandora.registry import registry


def block(index, group, order, placement):
    names = group.split()
    placed = REVIEW if placement == "last" else program("first", "first")
    descriptor = index.record("check")
    if not descriptor["volume"]:
        raise ValueError("Missing check volume")
    for bits in CUBE:
        scene = tuple((names[i], bits[i]) for i in order)
        case = {}
        for key, nodes in (("placed", placed), ("shared", program(shared=True))):
            output = run(nodes, scene, names)
            case[key] = dict(read=[output["state"][k] for k in ("u", "v")],
                             action=output["answer"])
        actions = volume_actions(index, {**descriptor, "case": case})
        seen = signals(case, actions)
        if seen["volume"]:
            raise ValueError(f"Volume mismatch on {scene}, inspect before pricing replay")
        # Price two buys only disagreements. Score after screening.
        fault = any(tuple(row["read"]) != bits[:2] for row in case.values())
        yield dict(bits="".join(map(str, bits)), case=case, fault=fault, **seen)


def counts(rows):
    checks = sum(r["read"] for r in rows)
    misses = sum(r["fault"] and not r["read"] for r in rows)
    hidden = sum(r["read"] and not r["action"] for r in rows)
    faults = sum(r["fault"] for r in rows)
    action_cost = sum(1 if r["action"] else 2 * r["fault"] for r in rows)
    return (len(rows), faults, checks, misses, hidden,
            2 * faults, action_cost,
            checks + 2 * misses, len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--placement", choices=("last", "first"))
    parser.add_argument("--order", choices=["".join(p) for p in permutations("012")])
    parser.add_argument("--group", choices=[g.split()[0] for g in NAMES])
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    index = registry(catalog())
    print("placed group order | N faults checks missed conflicts-hidden-by-action | cost none action Ego all-pairs")
    for placement in ([args.placement] if args.placement else ["last", "first"]):
        total = []
        for group, order in product(NAMES, permutations(range(3))):
            label = "".join(map(str, order))
            if (args.order and label != args.order) or (args.group and group.split()[0] != args.group):
                continue
            rows = list(block(index, group, order, placement))
            total.extend(rows)
            print(placement, group.split()[0], label, *counts(rows))
            if args.trace:
                for row in rows:
                    print(" ", row["bits"], row["case"], "review" if row["read"] else "defer",
                          "fault" if row["fault"] else "clean")
        print(placement, "total", *counts(total))


if __name__ == "__main__":
    main()
