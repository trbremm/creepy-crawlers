"""Cross-check saved losses by counting ordered training histories."""
import json
from itertools import product
from pathlib import Path

data = json.loads(Path(__file__).with_name("risk.json").read_text())
for row in data["results"]:
    visible = row["menu"] == "open"
    total, calls, fixed = 0, 0, 0
    # Counterfactual realized cost per action on each fresh twin.
    for age, (train, test) in enumerate(zip(row["train"], row["test"])):
        for jobs in (1, 2):
            costs = [(0, 4*jobs), (4*jobs, 0)]
            if visible:
                costs.append((3, 3))
            for history in product((0,1), repeat=8):
                mass = 1
                for bit in history:
                    mass *= train if bit else 8-train
                best = min(costs, key=lambda pair: sum(pair[b] for b in history))
                total += mass * ((8-test)*best[0] + test*best[1])
                calls += mass * (best == (3,3))
            trace, = [t for t in data["traces"] if t["age"] == (1,4)[age]
                      and t["label"] == str(tuple(row["train"]))
                      and t["access"] == row["menu"] and t["exposed"] == jobs]
            for weight, twin in zip((8-test, test), trace["twins"]):
                errors = sum(x!=y for x,y in zip(twin["forecasts"],twin["outcomes"]))
                fixed += weight * (4*errors + 3*int(twin["probe"] is not None))
    assert round(total/(32*8**8),6) == row["mean"]["noisy"]
    assert round(calls/(4*8**8),6) == row["noisyCalls"]
    assert fixed/32 == row["mean"]["frozen"]
print(len(data["results"]), "rows agree with ordered histories and deployed costs")
