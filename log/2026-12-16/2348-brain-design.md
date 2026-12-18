# Which predictions should reach the springs?

Design review on 4987fda5 with partner results d2264834 and sensory replay f8ba4728. Lookup Aster recursive returned L214. Reuse its mean and address-swap controls. Intervenability suggests a silent learning reader should preserve every inherited command. Any mismatch means the added path is already coupled. A shuffled route matching active movement would weaken the case for learned selection.

[Design and decisions](../../BRAIN_DESIGN.md). Rechecked existing summaries only. No fresh trials or qualification. From the repository root run

~~~python
import json
from pathlib import Path
from statistics import mean

for folder in ("frankenbolt-aster", "frankenbolt-aster-atlas"):
    trials = json.loads((Path(folder) / "trials.json").read_text())
    for arm, rows in trials.items():
        print(folder, arm, len(rows), mean(r["longest"] for r in rows),
              mean(r["cells"] for r in rows))
roots = {r["seed"]: r["longest"] for r in trials["flat"]}
savings = {r["seed"]: roots[r["seed"]] - r["longest"] for r in trials["plastic"]}
print(savings[1902], sum(savings.values()))
~~~

Aster and Storm gave 0.625 and 1.075 seconds. Recursive and first-level Atlas gave 0.7375 and 1.2375 seconds. Seed 1902 saved 2.7 of 4.0 seconds. Inspect the separate partner summary with
`git show d2264834:frankenbolt-partner-atlas/results.json`.
Yin's 5.33 versus 10 squares with the pull muted makes coverage a required outcome in the proposed comparison. No private sessions needed for these summaries.
