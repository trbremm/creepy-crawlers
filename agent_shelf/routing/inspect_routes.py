"""Descriptive diagnostics only. Never used to choose a route or change a score."""
from director import HOME, NAMES, SEEDS
import json
import re
import sys


def inspect(rows):
    for j, name in enumerate((*NAMES, "general")):
        by_task = [sum(r["answers"][j] == r["target"] for r in rows if r["key"].endswith("-"+str(k))) for k in range(3)]
        extra = 0
        for r in rows:
            if r["answers"][j] is not None:
                continue
            match = re.search(r"(?<![0-9.-])([0-9]+)[.?!]?\s*$", r["raw"][j])
            extra += bool(match and int(match[1]) == r["target"])
        print(name, "hits by task", by_task, "invalid ending in target", extra)
    lone = [r for r in rows if r["answers"][:3].count(r["target"]) == 1]
    print("lone correct", len(lone), {s:sum(r["hits"][s] for r in lone)
                                     for s in ("manual", *map(str,SEEDS))})
    print("all agree on route",sum(len({r["orders"][str(s)][0] for s in SEEDS}) == 1 for r in rows))
    for seed in SEEDS:
        changes = [r for r in rows if r["orders"][str(seed)][0] != 2]
        delta = [r["hits"][str(seed)] - r["hits"]["max"] for r in changes]
        print(seed, "calls per role", [sum(r["orders"][str(seed)][0] == j for r in rows) for j in range(3)],
              "wins/losses vs maximum", delta.count(1), delta.count(-1))


if __name__ == "__main__":
    report = json.loads((HOME/sys.argv[1]/"report.json").read_text())
    for name, result in report.items():
        print(name)
        inspect(result["trace"])
