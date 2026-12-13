"""Audit second bias screen and decompose COM relative to returning hand."""
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).parent / "results"
BIASES = (3., 2.5, 3.5)


def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines()]


def offsets(row, ms):
    if ms is None:
        ms = round(1000*row["scores"][1]["touchdown"])
    g = row["geometry"][str(ms)]
    return [g[3], g[5], g[3]-g[5], g[2]-g[4]]


def main():
    old = [r for suffix in ("dev", "fresh")
           for r in read(f"support_release_{suffix}.jsonl") if r["advance"] == "stiffness"]
    rows = read("support_bias_dev.jsonl")
    grid = {(r["seed"], r["flip"], r["bias"]): r for r in rows}
    worlds = [(r["seed"], r["flip"]) for r in old]
    assert len(grid) == len(rows) == 36
    for prior, w in zip(old, worlds, strict=True):
        base = grid[w + (3.,)]
        for field in ("scores", "first_violation", "final_loaded", "passed", "strict",
                      "through_touchdown", "targets"):
            assert prior[field] == base[field]
        for bias in BIASES:
            r = grid[w + (bias,)]
            mirror = grid[w[0], not w[1], bias]
            for field in ("strict", "through_touchdown", "passed", "first_violation"):
                assert r[field] == mirror[field]
            assert r["prefix"] == base["prefix"] and r["pressure"] == base["pressure"]
            assert max(map(int, r["pressure"])) == 5398
            for a, b in zip(r["scores"], mirror["scores"], strict=True):
                for field in ("seconds", "touchdown", "first_loss"):
                    assert a[field] == b[field]
        if not w[1]:
            def pressure(t):
                a, b, c, d = base["pressure"][str(t)]
                return a-b, c-d
            v, u = pressure(5398), pressure(5318)
            print(w[0], [grid[w+(a,)]["through_touchdown"] for a in BIASES],
                  [round(x, 6) for x in (*v, v[0]-u[0], v[1]-u[1])])
    for field in ("passed", "through_touchdown", "strict"):
        wins = {a: {w for w in worlds if grid[w+(a,)][field]} for a in BIASES}
        best = max(BIASES, key=lambda a: len(wins[a]))
        print(field, [len(wins[a]) for a in BIASES], "best", best,
              "oracle", len(set.union(*wins.values())))
        if field == "through_touchdown":
            for a in BIASES:
                print(a, "gains", sorted(wins[a]-wins[best]), "losses", sorted(wins[best]-wins[a]))
    for seed, ms in product((6813, 6743), (4000, 4600, None, 5400, 5800, 6600, 7600, 8000, 8160)):
        a, b = [offsets(grid[s, False, 3.], ms) for s in (seed, 6811)]
        print(seed, ms or "touch", [round(x-y, 3) for x, y in zip(a, b)])


if __name__ == "__main__":
    main()
