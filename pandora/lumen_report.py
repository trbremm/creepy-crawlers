"""Read the paired audit or reconstruct the exploratory parameter sweep."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from .lumen import PILOT, SEEDS, load, lumen, run, summarize

# Development only. These overrides never enter the two frozen genome cards.
GRID = {
    "parent": (4, False, {}),
    "original": (4, False, {}),
    "quiet": (4, True, {}),
    "fast": (4, False, dict(persistence=.32, resistance=52.)),
    "fastQuiet": (4, True, dict(persistence=.32, resistance=52.)),
    "persistent": (4, True, dict(persistence=.78)),
    "curious": (4, True, dict(exploration=5.6)),
    "wide": (4, True, dict(persistence=.78, exploration=5.6)),
    **{str(g): (g, True, {}) for g in (20, 50, 100)},
}


def pilot(job):
    name, seed = job
    strength, quiet, overrides = GRID[name]
    board = lumen.grow(lumen.write())
    board["recoil"].update(strength=strength, quiet=quiet)
    board["inquiry"].update(overrides)
    mode = "parent" if name == "parent" else "lumen"
    row = run(board, mode=mode, seed=seed, open=False)
    return dict(row, mode=name)


def report(folder):
    lives = load(folder / "lives.json")
    results = load(folder / "results.json")
    for room, opened in (("corner", False), ("open", True)):
        rows = [r for r in lives if r["open"] == opened]
        assert summarize(rows) == results[room]
        pairs = {(r["seed"], r["mode"]): r for r in rows}
        assert len(pairs) == len(rows) == len(SEEDS)*7
        print(room, "matched commands", sum(pairs[s, "matched"]["matchedTicks"] for s in SEEDS))
        for mode in results[room]:
            print(mode, *(round(results[room][mode][k], 5)
                          for k in ("stalls", "longest", "places", "motor", "travel", "dragError", "escaped")))
        for other in ("parent", "matched", "sparkII"):
            for key in ("stalls", "places"):
                delta = [pairs[s, "lumen"][key] - pairs[s, other][key] for s in SEEDS]
                omit = [mean(delta[:i] + delta[i+1:]) for i in range(len(delta))]
                print("Lumen minus", other, key, delta, "leave-one-out", min(omit), max(omit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(pilot, [(m, s) for m in GRID for s in PILOT]))
        for name, row in summarize(rows).items():
            print(name, row["stalls"], row["places"])
    else:
        report(Path(__file__).resolve().parents[1] / "frankenbolt-lumen")
