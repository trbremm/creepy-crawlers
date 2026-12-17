"""Independent torus reference. Run python -m playground.highlife.check."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from ca.ca import ca_step

HERE = Path(__file__).parent
patches = ((np.arange(512)[:, None] >> np.arange(9)) & 1).astype("uint8")
target = ca_step(patches.reshape(-1, 3, 3), "highlife")[:, 1, 1]
grid = (np.random.default_rng(999).random((1, 16, 16)) < .35).astype("uint8")
request = json.dumps(grid[0].tolist()).encode()
truth = []
for _ in range(200):
    grid = ca_step(grid, "highlife")
    truth.append(grid[0])


MODE = "erasure" if "--erasure" in sys.argv else "swaps" if "--swaps" in sys.argv else "full"


def run():
    return subprocess.check_output(["node", HERE/"bench.cjs", MODE], input=request)


if __name__ == "__main__":
    data = run()
    assert data == run(), "fresh Node process changed the results"
    raw = np.c_[patches, np.ones(512)]
    baseline = raw @ np.linalg.lstsq(raw, 2*target.astype(float)-1, rcond=None)[0]
    results = dict(raw_linear_errors=int(((baseline > 0) != target).sum()), models={})
    for row in json.loads(data):
        errors = {key: int((row[key] != target).sum()) for key in ("bitsOut", "cut", "sever")}
        assert errors["bitsOut"] == 0 and errors["cut"] and errors["sever"]
        assert np.array_equal(row["steps"], truth)
        results["models"][row["seed"]] = dict(errors=errors, exact_live_ticks=len(truth))
    out = json.dumps(results, indent=2)
    print(out)
    path = {"erasure": HERE.parents[1]/"erasure/evidence.json",
            "swaps": HERE/"swap-evidence.json", "full": HERE/"evidence.json"}[MODE]
    path.write_text(out+"\n", encoding="utf8")
