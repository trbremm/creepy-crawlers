"""Run python agent_shelf/information/selector_deadline.py from the repo root."""
import csv
from itertools import product
from pathlib import Path
import sys

import branch

sys.path.insert(0, str(branch.ROOT / "library"))
import lib

REV = "9ff2b54a44fdddd17fe5ef7d37995ffe2e030a62"
SLOTS = ("before_read", "before_route", "after_route", "after_commit")


def trial(route, stale, slot, content, mode, b):
    payload = {"correct": 1-stale, "stale": stale, "withheld": None}[content]
    events = [] if payload is None else [f"send={payload}"]
    belief = stale

    def deliver(now):
        nonlocal belief
        if slot == now and payload is not None:
            events.append(f"arrive={payload}")
            events.append(f"handler_read={payload}")
            if mode != "discard":
                belief = payload
            events.append(f"belief={belief}")

    def ask(query):
        if query == "read selector":
            events.append(f"decision_read={belief}")
            return belief
        value = {"read A": 0, "read B": b}[query]
        events.append(f"{query}={value}")
        return value

    def instrument(reply, left, right):
        if len(left) == 3:
            deliver("before_route")
            if mode == "reread":
                reply = ask("read selector")
            events.append(f"route_input={reply}")
            subtree = route(reply, left, right)
            events.append(f"subtree={subtree[0]}")
            deliver("after_route")
            return subtree
        return route(reply, left, right)

    def decide(f):
        _, action = branch.converse(branch.GENOME, ("selector", "A", "B"), ask, f)
        events.append("commit=" + action)
        return action

    deliver("before_read")
    first = decide(instrument)
    at_commit = belief
    deliver("after_commit")
    second = decide(route)
    return [stale, slot, content, mode, at_commit, first, second, " ".join(events)]


def run():
    rows = []
    for seed in branch.SEEDS:
        weights = lib.load(f"hive_branch_s{seed}")
        route = branch.volume({k: v.numpy().astype(float) for k, v in weights.items()},
                              branch.deployment())
        for b, stale, slot in product((0, 1), (0, 1), SLOTS):
            for content in ("correct", "stale", "withheld"):
                rows.append([seed, b, *trial(route, stale, slot, content, "normal", b)])
            for mode in ("reread", "discard"):
                rows.append([seed, b, *trial(route, stale, slot, "correct", mode, b)])
    return rows


if __name__ == "__main__":
    with Path(__file__).with_suffix(".csv").open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow("revision seed B stale slot content mode belief_at_commit first second events".split())
        for row in run():
            writer.writerow([REV, *row])
