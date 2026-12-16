"""Generate new, disjoint Horizon exam tables."""
import json
import sys
import numpy as np
from .associative_explorer import OUT
from .horizon_trace_trials import memory, physical


def generate(task):
    start = {"motion":69101, "memory":69201}[task]
    seeds = list(range(start, start+16))
    table, checks = memory(seeds) if task == "memory" else (physical(seeds,3), [])
    assert np.isfinite(table).all()
    path = OUT / "consequences" / (task+".json")
    path.write_text(json.dumps(dict(seeds=seeds, checks=checks, table=table.tolist())))
    print(task, table.shape)


if __name__ == "__main__":
    generate(sys.argv[1])
