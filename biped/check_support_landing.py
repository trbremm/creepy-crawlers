"""Audit the local development screen, including legacy end-window timestamps."""
from itertools import product
import json
from pathlib import Path

from toddler_support_landing import OFFSETS

ROOT = Path(__file__).parent / "results"


def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines()]


def key(r):
    return r["seed"], r["flip"], r["pulse"], tuple(r["offset"])


def main():
    grid = {}
    for r in read("support_landing_dev.jsonl"):
        assert key(r) not in grid
        grid[key(r)] = r
    worlds = list(product((6741, 6743, 6747), (False, True)))
    actions = list(product((False, True), OFFSETS))
    assert set(grid) == {w + a for w in worlds for a in actions}
    for r in grid.values():
        reference = grid[r["seed"], False, r["pulse"], tuple(r["offset"])]
        for field in ("passed", "through_touchdown", "strict", "first_violation", "first_exclusion"):
            assert r[field] == reference[field]
        for s, t in zip(r["scores"], reference["scores"], strict=True):
            for field in ("seconds", "first_loss", "touchdown", "supported_return"):
                assert s[field] == t[field]
    neutral = 0
    for old in read("support_fine_dev.jsonl"):
        if old["kind"] == "script" or (old["kind"] == "pulse" and old["action"] == .2):
            r = grid[old["seed"], old["flip"], old["kind"] == "pulse", (0, 0)]
            for field in ("scores", "first_violation", "final_loaded", "passed", "through_touchdown", "strict"):
                assert old[field] == r[field], field
            neutral += 1
    assert neutral == 12
    repeats = read("support_landing_contacts.jsonl")
    assert {key(r) for r in repeats} == set(product((6741, 6747), (False, True), (True,), ((0, 0), (0, 6))))
    for r in repeats:
        old = grid[key(r)]
        assert all(r[k] == old[k] for k in old if k != "first_exclusion")
        if r["seed"] == 6747 and r["offset"] == [0, 6]:
            # The first export checked fraction only at window end. Count
            # consecutive misses here using its saved, inclusive segments.
            start, end, knee, loaded = r["contacts"][-1]
            assert start <= 10.7 and end >= 10.76 and not knee and not loaded
            assert r["scores"][-1]["returned_fraction"] == 0
            assert r["first_violation"] == 10.932
            print(key(r), "31st miss at", 10.7 + 30*.002)
    window = read("support_landing_window.jsonl")
    assert len(window) == 4
    for r in window:
        old = next(t for t in repeats if key(t) == key(r))
        assert all(r[k] == old[k] for k in old if k != "first_exclusion")
        expected = [10.76, "recovery"] if r["offset"] == [0, 6] else [9.47, "tilt"]
        assert r["first_exclusion"] == expected
    print("Matched neutral scores", neutral, "contact repeats", len(repeats))
    for field in ("passed", "through_touchdown", "strict"):
        counts = [sum(grid[w+a][field] for w in worlds) for a in actions]
        oracle = sum(any(grid[w+a][field] for a in actions) for w in worlds)
        print(field, counts, "best", max(counts), "oracle", oracle)


if __name__ == "__main__":
    main()
