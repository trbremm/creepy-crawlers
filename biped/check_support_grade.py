"""Audit graded pulse and compare collider, loaded location and point velocity."""
import json
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent / "results"
LEVELS = (0., .2, .5)


def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines()]


def main():
    old = [r for suffix in ("dev", "fresh")
           for r in read(f"support_release_{suffix}.jsonl") if r["advance"] == "stiffness"]
    rows = read("support_grade_dev.jsonl")
    grid = {(r["seed"], r["flip"], r["amount"]): r for r in rows}
    worlds = [(r["seed"], r["flip"]) for r in old]
    assert len(grid) == len(rows) == 36
    for prior, w in zip(old, worlds, strict=True):
        base = grid[w + (.2,)]
        for field in ("scores", "first_violation", "final_loaded", "passed", "strict",
                      "through_touchdown", "targets"):
            assert prior[field] == base[field]
        for amount in LEVELS:
            r = grid[w + (amount,)]
            mirror = grid[w[0], not w[1], amount]
            assert r["scores"][:2] == base["scores"][:2]
            for field in ("strict", "through_touchdown", "passed", "first_violation"):
                assert r[field] == mirror[field]
            assert r["prefix"] == base["prefix"] and r["pressure"] == base["pressure"]
            for a, b in zip(r["scores"], mirror["scores"], strict=True):
                for field in ("seconds", "touchdown", "first_loss"):
                    assert a[field] == b[field]
        if not w[1]:
            v, u = (np.array(base["pressure"][str(i)]) for i in (8158, 8078))
            print(w[0], np.round(v, 5), np.round(v-u, 5),
                  [grid[w+(a,)]["through_touchdown"] for a in LEVELS])
    for field in ("passed", "through_touchdown", "strict"):
        wins = {a: {w for w in worlds if grid[w+(a,)][field]} for a in LEVELS}
        print(field, [len(wins[a]) for a in LEVELS], "oracle", len(set.union(*wins.values())))
        if field == "through_touchdown":
            for a in LEVELS:
                print(a, "gains", sorted(wins[a]-wins[.2]), "losses", sorted(wins[.2]-wins[a]))

    observed = {}
    for item in read("support_grade_contact.jsonl"):
        r, samples = item["result"], item["samples"]
        key = r["seed"], r["flip"]
        assert r == grid[key+(.2,)]
        first = round(1000*r["scores"][1]["touchdown"])
        assert list(map(int, samples)) == list(range(first, 5801, 2))
        trace = np.array([v + [np.nan]*(9-len(v)) for v in samples.values()])
        loaded = trace[:, 0] > .01
        assert np.array_equal(loaded, np.isfinite(trace[:, 4]))
        assert np.all(trace[loaded, 1] == 1)
        observed[key] = trace
        if not r["flip"]:
            for start, stop in ((first, 5000), (5000, 5400), (5400, 5800)):
                block = trace[(start-first)//2:(stop-first)//2+1]
                delta = block[-1, 2:6]-block[0, 2:6]
                # Point delta compares endpoints. Skip unloaded ticks in integrals.
                assert np.all(np.isfinite(delta))
                missing = np.flatnonzero(block[:-1, 0] <= .01)
                if len(missing):
                    print("unloaded ms", start + missing*2)
                integral = .002*np.nansum(block[:-1, 6:9], axis=0)
                print(key[0], start, stop, np.round(delta, 3), np.round(integral, 3))
    assert set(observed) == set(product((6811, 6813, 6743), (False, True)))
    for seed in (6811, 6813, 6743):
        assert np.array_equal(np.isnan(observed[seed, False]), np.isnan(observed[seed, True]))
        print(seed, "mirror max absolute residual",
              np.nanmax(abs(observed[seed, False]-observed[seed, True]), axis=0))


if __name__ == "__main__":
    main()
