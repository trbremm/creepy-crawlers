"""Check the frozen comparison without replaying the animals."""
import json
from pathlib import Path
import sys

from .lesson_exchange import SEEDS, ARMS, CASES, FIXED, compare, challenge, choose, intervention, ROOT


def archived_translation():
    data = json.loads((ROOT/"frankenbolt-aurora"/"school.json").read_bytes())
    pairs = [(r["seed"], intervention(r["sequential"]), intervention(r["frozen"]))
             for r in data["forks"]]
    if pairs != [(5121, 1, 5), (5122, 1, 1), (5123, 1, 1)]:
        raise ValueError("Archived diagnoses lost")
    return pairs


def reachable():
    """Enumerate both threshold outcomes per lesson under the actual planner."""
    frontier = [[]]
    for _ in range(4):
        next_rows = []
        for rows in frontier:
            mask = choose(rows)["next"]
            for places in (12, 5):
                next_rows.append(rows + [dict(mask=mask, places=places, stalls=0)])
        frontier = next_rows
    changes = {}
    for rows in frontier:
        decision = choose(rows)
        if decision["reason"] == "practice diagnosed cause":
            changes[tuple(r["places"] for r in rows)] = decision["next"]
    if changes != {(12, 5, 5, 5): 4}:
        raise ValueError("Reachable lessons changed")
    return changes


def check(report, replay=False):
    if report["seeds"] != SEEDS or report["cases"] != json.loads(json.dumps(CASES)):
        raise ValueError("Held-out grid changed")
    schools = {(s["seed"], s["arm"]): s for s in report["schools"]}
    if len(schools) != 36 or len(report["schools"]) != 36:
        raise ValueError("Incomplete childhoods")
    trials = {(t["seed"], t["arm"]): t["results"] for t in report["trials"]}
    if len(trials) != 60 or len(report["trials"]) != 60:
        raise ValueError("Incomplete trials")
    for i, seed in enumerate(SEEDS):
        donor = SEEDS[(i+1) % len(SEEDS)]
        exchanged = schools[seed, "exchanged"]
        if exchanged["donor"] != donor or exchanged["schedule"] != schools[donor, "adaptive"]["schedule"]:
            raise ValueError("Donor mismatch")
        if tuple(schools[seed, "fixed"]["schedule"]) != FIXED:
            raise ValueError("Fixed schedule changed")
        for arm in ARMS:
            tests = trials[seed, arm]
            if len(tests) != 12 or any(t["first"] not in (None, *range(1, 61)) or t["mask"] != 7 for t in tests):
                raise ValueError("Invalid escape test")
            if arm == "passive" and any(t["effort"] for t in tests):
                raise ValueError("Passive motor drive")
            if arm in ("newborn", "passive"):
                continue
            school = schools[seed, arm]
            rows = school["lessons"]
            if len(rows) != 6 or school["schedule"] != [r["mask"] for r in rows]:
                raise ValueError("Invalid childhood")
            for j, r in enumerate(rows):
                if not r["replayed"] or r["samples"] != 180*(j+1) or r["mask"] != r["choice"]["next"]:
                    raise ValueError("Lost lesson or rest")
                if replay and arm == "adaptive" and choose(rows[:j]) != r["choice"]:
                    raise ValueError("Planner replay mismatch")
            if school["schedule"] == schools[seed, "adaptive"]["schedule"]:
                if tests != trials[seed, "adaptive"]:
                    raise ValueError("Identical schooling diverged")
    count = len({tuple(schools[s, "adaptive"]["schedule"]) for s in SEEDS})
    summary, intervals = compare(report["trials"])
    passed = count > 1 and all(lo > 0 for lo, _ in intervals.values())
    if (count, summary, intervals, passed) != tuple(report[k] for k in (
            "schedulesDistinct", "summary", "intervals", "passed")):
        raise ValueError("Aggregate mismatch")
    if replay and report["challenge"] != challenge():
        raise ValueError("Synthetic replay mismatch")
    return summary, intervals, passed


if __name__ == "__main__":
    print(archived_translation(), reachable())
    print(check(json.loads(Path(sys.argv[1]).read_bytes()), replay=True))
