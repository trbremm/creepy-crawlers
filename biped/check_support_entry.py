"""Audit entry clocks and pressure available before each command."""
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).parent / "results"
CLOCKS = (None, 7840, 8000)


def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines()]


def main():
    old = [r for suffix in ("dev", "fresh")
           for r in read(f"support_release_{suffix}.jsonl") if r["advance"] == "stiffness"]
    rows = read("support_entry_dev.jsonl")
    grid = {(r["seed"], r["flip"], r["onset"]): r for r in rows}
    worlds = [(r["seed"], r["flip"]) for r in old]
    assert len(grid) == len(rows) == 36
    for prior, w in zip(old, worlds, strict=True):
        base = grid[w + (None,)]
        for field in ("scores", "first_violation", "final_loaded", "passed", "strict",
                      "through_touchdown", "targets"):
            assert prior[field] == base[field]
        for onset in CLOCKS:
            r = grid[w + (onset,)]
            mirror = grid[w[0], not w[1], onset]
            assert r["scores"][:2] == base["scores"][:2]
            for field in ("strict", "through_touchdown", "passed", "first_violation"):
                assert r[field] == mirror[field]
            if onset:
                k = str(onset)
                assert r["prefixes"][k] == base["prefixes"][k]
                assert r["pressure"][k] == base["pressure"][k]
        if not w[1]:
            print(w[0], [grid[w+(a,)]["through_touchdown"] for a in CLOCKS])
            for t in CLOCKS[1:]:
                v, u = (base["pressure"][str(i)] for i in (t, t-80))
                print(t, [round(x, 5) for x in (*v, v[0]-u[0], v[1]-u[1])])
    for field in ("passed", "through_touchdown", "strict"):
        counts = [sum(grid[w+(a,)][field] for w in worlds) for a in CLOCKS]
        oracle = sum(any(grid[w+(a,)][field] for a in CLOCKS) for w in worlds)
        print(field, counts, "best clock", max(counts), "oracle", oracle)
    detail = read("support_entry_detail.jsonl")
    assert len(detail) == 12
    assert {(r["seed"], r["flip"], r["onset"]) for r in detail} == set(
        product((6813, 6811), (False, True), CLOCKS))
    for r in detail:
        original = grid[r["seed"], r["flip"], r["onset"]]
        assert all(r[k] == original[k] for k in original)
        print(r["seed"], r["flip"], r["onset"], len(r["entry_losses"]), r["diagnostic_ms"])


if __name__ == "__main__":
    main()
