"""Classify all 552 ordered pairs of distinct permutation lessons."""
import json
from itertools import permutations
from .curriculum import trial, LETTERS, partitions


def experiment():
    words = list(map("".join, permutations(LETTERS)))
    groups = {}
    for a, b in permutations(words, 2):
        overlap = len(set(a[:2]) & set(b[:2]))
        key = f"{overlap} shared, last {'same' if a[-1]==b[-1] else 'different'}"
        row = groups.setdefault(key, dict(count=0, success=0, calls=0))
        result = trial((a, b))
        row["count"] += 1
        row["calls"] += result["words"]
        if not result["failure"]:
            row["success"] += 1
            row.setdefault("example", [a, b])
        else:
            row.setdefault("failed", [a, b, result["failure"]])
    for row in groups.values():
        if not row["success"]:
            continue
        for label, size in (("full", 4), ("trim", 3)):
            seeds = [w[:size] for w in row["example"]]
            tests = [trial(seeds, code, q) for code in (*partitions(), "deliveries") for q in (3, 4)]
            row[label] = dict(success=sum(not r["failure"] for r in tests),
                              queries=sum(r["words"] for r in tests))
    return groups


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
