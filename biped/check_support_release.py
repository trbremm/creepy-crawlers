"""Check frozen release results against previous landings and physical mirrors."""
import json
from itertools import product
from pathlib import Path

from toddler_support_release import ARMS

ROOT = Path(__file__).parent / "results"


def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines()]


def audit(label, seeds):
    rows = read(f"support_release_{label}.jsonl")
    grid = {(r["seed"], r["flip"], r["advance"]): r for r in rows}
    worlds = list(product(seeds, (False, True)))
    assert len(rows) == len(grid) and set(grid) == set(product(seeds, (False, True), ARMS))
    if label == "dev":
        previous = [r for r in read("support_landing_dev.jsonl")
                    if r["pulse"] and r["offset"] == [0, 6]]
        assert len(previous) == len(worlds)
        for old in previous:
            new = grid[old["seed"], old["flip"], None]
            for k in ("scores", "first_violation", "final_loaded", "passed", "strict", "through_touchdown"):
                assert old[k] == new[k]
    for seed, flip in worlds:
        group = [grid[seed, flip, arm] for arm in ARMS]
        for field in ("prefix", "targets"):
            assert len({r[field] for r in group}) == 1
        for r in group:
            assert r["trace"][:45] == group[0]["trace"][:45]
            assert r["scores"][:2] == group[0]["scores"][:2]
            mirror = grid[seed, not flip, r["advance"]]
            for field in ("passed", "through_touchdown", "strict", "first_violation"):
                assert r[field] == mirror[field]
            for a, b in zip(r["scores"], mirror["scores"], strict=True):
                for field in ("seconds", "touchdown", "first_loss"):
                    assert a[field] == b[field]
        if not flip:
            print(seed, [(r["advance"], r["through_touchdown"], r["scores"][2]["seconds"],
                          r["first_violation"]) for r in group])
    for field in ("passed", "through_touchdown", "strict"):
        counts = [sum(grid[s, f, a][field] for s, f in worlds) for a in ARMS]
        oracle = sum(any(grid[s, f, a][field] for a in ARMS) for s, f in worlds)
        print(label, field, counts, "best clock", max(counts), "oracle", oracle)


if __name__ == "__main__":
    audit("dev", (6741, 6747, 6743))
    audit("fresh", (6811, 6813, 6817))
