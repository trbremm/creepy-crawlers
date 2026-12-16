"""Audit development grid and replay causal touch streams, without fitting."""
import argparse
import json
from itertools import permutations
from pathlib import Path
from statistics import mean

from toddler_support import sweep


def load(directory, mode):
    path = directory / f"support_{mode}_dev.jsonl"
    rows = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        # Earliest sweep recorded just a scalar or "pair".
        if "kind" not in r:
            a = r["action"]
            r.update(kind="pair" if a == "pair" else "shift" if a else "script",
                     action=0. if a == "pair" else a, onset=160 if a and a != "pair" else 0)
        key = (r["seed"], r["flip"], (r["kind"], r["action"], r["onset"]))
        assert key not in rows
        rows[key] = r
    return rows


def replay(streams, failures, region, delta, deadline):
    def read(trace, i):
        f = trace[i]
        return f["lift_" + region] - f["plant_" + region]

    def rank(values):
        return mean((1 if a > b else .5 if a == b else 0)
                    for a, failed in zip(values, failures) if failed
                    for b, other in zip(values, failures) if not other)

    scores, shuffled = [], []
    for age in range(0, 20, 2):
        i = (deadline-age)//2
        assert len({t[i]["shift"] for t in streams}) == 1
        values = [read(t, i) - (read(t, i-40) if delta else 0) for t in streams]
        scores.append(rank(values))
        orders = (permutations(values) if len(values) <= 6 else
                  (values[j:] + values[:j] for j in range(len(values))))
        shuffled.extend(rank(p) for p in orders)
    print(region, "change" if delta else "level", deadline, "rank", min(scores),
          max(scores), "shuffled", mean(shuffled), "off/clock", rank([0]*len(streams)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).parent / "results")
    parser.add_argument("--seeds", nargs="+", type=int, default=[6741, 6743, 6747])
    args = parser.parse_args()
    worlds = [(seed, flip) for seed in args.seeds for flip in (False, True)]
    grid = {}
    for mode in ("shift", "pulse", "fine"):
        rows = load(args.directory, mode)
        assert set(rows) == {(s, f, a) for s, f in worlds for a in sweep(mode)}
        for key, row in rows.items():
            if key in grid:
                old = grid[key]
                for field in ("passed", "strict", "first_violation", "final_loaded"):
                    assert old[field] == row[field]
                for a, b in zip(old["scores"], row["scores"], strict=True):
                    assert all(b[k] == v for k, v in a.items() if k != "touchdown" or a["interval"])
            grid[key] = row
    actions = list(dict.fromkeys(k[2] for k in grid))
    for action in actions:
        runs = [grid[s, f, action] for s, f in worlds]
        print(action, "reference", sum(r["passed"] for r in runs),
              "uninterrupted", sum(r["strict"] for r in runs))
        for a, b in zip(runs[::2], runs[1::2]):
            assert a["passed"] == b["passed"]
            for x, y in zip(a["scores"], b["scores"], strict=True):
                assert (x["seconds"], x["first_loss"]) == (y["seconds"], y["first_loss"])
    for field in ("passed", "strict"):
        print(field, "oracle", sum(any(grid[s, f, a][field] for a in actions
                                      if a[0] != "pair") for s, f in worlds))
    for flip in (False, True):
        lift, plant = ("right", "left") if flip else ("left", "right")
        streams, failures = [], []
        for seed in args.seeds:
            r = grid[seed, flip, ("script", 0., 0)]
            streams.append([{k.replace(lift, "lift").replace(plant, "plant"): v
                             for k, v in frame.items()} for frame in r["trace"]])
            loss = r["scores"][-1]["first_loss"]
            failures.append(loss is not None and loss < .48)
        if all(failures) or not any(failures):
            print("No mixed early outcomes for ranking")
            continue
        for deadline in (160, 240):
            for region in ("rear", "palm"):
                for delta in (False, True):
                    replay(streams, failures, region, delta, deadline)


if __name__ == "__main__":
    main()
