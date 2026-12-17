"""Compare each start with itself, keeping earlier trials separate."""
from pathlib import Path
from statistics import mean

from .lumen_release import load, summarize


def report(rows):
    by_seed = {}
    for row in rows:
        group = by_seed.setdefault(row["seed"], {})
        assert row["mode"] not in group
        group[row["mode"]] = row
    averages = summarize(rows)
    print("arm, mean stalled ticks, longest, cells, escapes, mean motor command")
    for mode, r in averages.items():
        print(mode, r["stalls"], r["longest"], r["places"],
              sum(g[mode]["escaped"] for g in by_seed.values()), round(r["motor"], 3))
    if "matched" in averages:
        print("Matched ticks", sum(g["matched"]["matchedTicks"] for g in by_seed.values()))
    for other in ("lumen", "parent", "matched", "noCuriosity"):
        if other not in averages:
            continue
        for key in ("places", "stalls"):
            d = [g["release"][key]-g[other][key] for g in by_seed.values()]
            omit = [mean(d[:i]+d[i+1:]) for i in range(len(d))]
            print("Release minus", other, key, d, "omitting one", round(min(omit), 2), round(max(omit), 2))


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "frankenbolt-lumen-release"
    for panel in ("earlier", "corner", "open"):
        print(panel)
        report(load(root / (panel + ".json")))
