# What deserves a motor connection?

Review 17 December, 08:46 Amsterdam. Starting design f2b85277, main through a822c0ab. The four source commits below are branch leads. This is a reanalysis of archived measurements. No fresh births or hardware trials.

Prediction before the paired check. Intervenability suggests that cutting gain while retaining selective recall should cost speed tracking under drag in each Spark life. A mixed sign would weaken the case for testing gain first. Lookup spark recall suggested L102 on reading delayed context. A successful read alone cannot establish motor value. Reuse L214 by scoring competing readers separately from their influence.

Run this block with Python from the repository after fetching the source branches. It reads committed public summaries only. Spark error is mean absolute speed error in cm/s. The last column is mean motor command in the drag window. Pulse columns use a 300-site reader. Cajal pairs count correct reports and right selections.

~~~python
import json
import subprocess
from statistics import mean

def read(spec):
    return json.loads(subprocess.check_output(["git", "show", spec]))

lives = read("fa5f2d8d:frankenbolt-spark-adaptive/lives.json")
for mode in ("adaptive", "fixed"):
    rows = {r["seed"]: r for r in lives if r["mode"] == mode}
    assert sorted(rows) == [2701, 2702, 2703]
    for seed, row in sorted(rows.items()):
        print(seed, mode, *(round(100*row[p]["error"], 4)
                            for p in ("pre", "drag", "recovery")), row["drag"]["motor"])

pulse = read("0cdb233a:chorus-arrow/pulse-fresh.json")
for arm in ("flat", "flat_fast_quiet", "flat_half", "arrow_half"):
    rows = sorted((r for r in pulse if r["arm"] == arm), key=lambda r: r["seed"])
    assert [r["seed"] for r in rows] == [81, 82, 83]
    for metric in ("fast", "lag16"):
        values = [r["300"][metric] for r in rows]
        print(arm, metric, values, mean(values))

bench = read("a0225685:cajal/school/scores.json")
for arm in ("learned", "no_writes", "erase_probe", "erase_report", "swapped",
            "swapped_school", "restored"):
    print(arm, list(map(sum, zip(*(r[arm] for r in bench.values())))))

rest = read("726e8b69:frankenbolt-spark-episodic/results.json")
for target in ("early", "recent", "unseen"):
    print(target, sorted((rest[a][target], a)
                          for a in ("none", "priority", "uniform", "lifetime")))
~~~

## Decisions

All three Spark pairs agreed across all three windows. Adaptive error was higher before drag, lower under drag and lower during recovery. The drag window used about 60% more command. The experiment leaves open whether the timing of effort matters. A motor command is not an energy measurement.

Chorus improved both fast capacity and lag-16 squared correlation on 3/3 seeds with only the fast input attenuated. Halving both failed to improve lag 16 on seed 82. In Cajal the report cut preserved 456 right choices while correct answers fell from 442 to 263. A good probe can hide a failed reader. In Spark the priority replay ranked first for recent timing and last for early and unfamiliar timing. The archive comparison does not justify a default sleep policy.

See the [design](../../BRAIN_DESIGN.md) for scope and controls. These are decisions about existing leads. Each task has a different target and none of these measurements compares Spark directly against Aster.
