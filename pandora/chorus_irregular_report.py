"""Summarize #608 in matched port order."""
import json
import numpy as np
from pandora.chorus_irregular import OUT


def report(data):
    rows = [d["rows"] for d in data]
    print("reader     pulse16 pulse32 signs16 signs32 fast")
    for arm in rows[0]:
        obs = [row[arm] for row in rows]
        signs = np.sum([r["correct"] for r in obs], 0) / np.sum([r["events"] for r in obs], 0)
        values = [np.mean([r[k] for r in obs]) for k in ("pulse16", "pulse32", "fast")]
        print(f"{arm:10}", *(f"{v:.5f}" for v in (*values[:2], *signs, values[2])))
    for arm, control in [("pooled", "original"), ("adaptive", "pooled"),
                         ("adaptive", "frozen"), ("adaptive", "shuffled")]:
        print(arm, "minus", control)
        for key in ("pulse16", "pulse32", "fast"):
            delta = np.array([r[arm][key] - r[control][key] for r in rows])
            print(key, f"{delta.mean():+.6f}", int(sum(delta > 0)), "wins")


if __name__ == "__main__":
    report(json.loads(OUT.read_text(encoding="utf8")))
