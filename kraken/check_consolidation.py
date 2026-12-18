"""Recount archived trials across branches. Run with Python 3 from a full clone."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SPREAD = "0142592d644c5d48ef9eee37cf83cb762e16931b"
MOIRE = "9e867bf2308e05af9e7b69c991054291da32ad46"
FOOD = "50e770fd58a8249460d2c3a009d3761c7c275d78"


def read(commit, path):
    return json.loads(subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=ROOT))


def check():
    if not __debug__:
        raise RuntimeError("Run without -O to enable evidence checks")
    spread = read(SPREAD, "log/2026-12-18/2148-kraken-spread.json")
    for arm in ("majority", "reversePair", "extendFirst", "extendSecond"):
        rows = [r for r in spread["rows"] if r["arm"] == arm]
        assert len(rows) == len({(r["seed"], r["world"], r["bits"]) for r in rows}) == 48
        assert all(r["first"] == r["target"] and r["held"] == 25 for r in rows)
        rival = sum(r["rival"] == r["target"] for r in rows)
        assert rival == (0 if arm == "extendFirst" else 48)
        print(arm, "48 holds, spread rival", rival)

    trials = []
    for i in range(3):
        early, late = [read(MOIRE, f"kraken/results/moire-v1/{name}{i}.json")
                       for name in ("reaches", "extended")]
        assert early["cases"] == late["cases"]
        assert len(early["rows"]) == len(late["rows"]) == 48
        assert len({(r["arm"], r["j"]) for r in early["rows"]}) == 48
        for a, b in zip(early["rows"], late["rows"]):
            assert a == dict(b, held=min(b["held"], 80 - b["at"]))
            trials.append((a, b))
    for arm, expected in [("live", (48, 16, 48)), ("replay", (39, 13, 39)),
                          ("cut", (24, 24, 24))]:
        pairs = [(a, b) for a, b in trials if a["arm"] == arm]
        assert len(pairs) == 48
        hits = [(a, b) for a, b in pairs if a["first"] == a["target"]]
        counts = (len(hits), sum(a["held"] == 25 for a, b in hits),
                  sum(b["held"] == 25 for a, b in hits))
        print(arm, "first, deadline, follow-up", counts)
        assert counts == expected

    def food(name, i):
        return read(FOOD, f"kraken/results/forage-v1/{name}{i}.json")

    for mode, expected in [("live", (46, 55, 0)), ("frozen", (36, 47, 3))]:
        rich = lean = finished = 0
        for i in range(3):
            short = food("lean-" + mode, i)["timeline"]
            long = food("long-" + mode, i)
            full = food(mode, i)["timeline"]
            assert len(full) == 24 and len(short) == 32
            assert short == long["timeline"][:32]
            rich += sum(r["result"] == "+" for r in full)
            lean += sum(r["result"] == "+" for r in short)
            assert (long["ticks"] == 64 * 241) == (long["final"] > 0)
            finished += long["final"] > 0
            print(mode, i, "seconds", long["ticks"] / 50, "reserve", long["final"])
        print(mode, "rich meals, lean meals, completions", rich, lean, finished)
        assert (rich, lean, finished) == expected


if __name__ == "__main__":
    check()
