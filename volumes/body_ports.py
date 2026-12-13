"""Replay the fixed touch comparison in BODY_PORTS.md. Standard library only."""
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path


def replay():
    spec = json.loads(Path(__file__).with_suffix(".json").read_text())
    ports = spec["profiles"]["ciliate"]["inputs"]
    assert ports == ["touch.front", "touch.rear"]
    cases = list(product((0, 0.5, 1), repeat=2))
    print(*ports, "sum difference dominant contact")
    groups = defaultdict(lambda: defaultdict(list))
    for front, rear in cases:
        total, delta = front + rear, rear - front
        site = "rear" if delta > 0 else "front" if delta < 0 else "tie"
        contact = int(total > 0)
        print(front, rear, total, delta, site, contact)
        assert ((total - delta) / 2, (total + delta) / 2) == (front, rear)
        for name, key in [("sum", total), ("difference", delta),
                          ("both", (total, delta))]:
            groups[name][key].append((site, contact))

    print("encoding distinct_messages best_site best_contact best_joint out_of")
    for name, buckets in groups.items():
        # A deterministic reader can select one answer per identical message.
        scores = []
        for read in (lambda x: x[0], lambda x: x[1], lambda x: x):
            scores.append(sum(max(Counter(map(read, rows)).values())
                              for rows in buckets.values()))
        print(name, len(buckets), *scores, len(cases))


if __name__ == "__main__":
    replay()
