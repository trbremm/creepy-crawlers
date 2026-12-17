"""Read archived motor intents against their same-tick memory cuts."""
import gzip
import json
import math
from pathlib import Path
import sys


def read(path):
    with gzip.open(path) as f:
        return json.load(f)


def compare(folder):
    for line in (folder / "panel.jsonl").read_text().splitlines():
        case = json.loads(line)
        if "error" in case:
            print(case["seed"], case["error"])
            continue
        name = case["name"]
        live = read(folder / f"{name}.json.gz")["live"]["rows"]
        cut = read(folder / f"{name}-control.json.gz")["cut"]["rows"]
        angles = [math.degrees(math.remainder(a["heading"] - b["heading"], math.tau))
                  for a, b in zip(live, cut, strict=True)]
        peak = max(range(len(angles)), key=lambda i: abs(angles[i]))
        print(name, "peak tick", peak, "minimum speed",
              round(min(r["speed"] for r in live + cut), 5))
        for i in sorted({39, peak, 159}):
            row = live[i]
            print(i, "degrees, familiarity, input x/y, speed",
                  *(round(x, 6) for x in (angles[i], row["familiar"],
                                          *row["input"], row["speed"])))


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
