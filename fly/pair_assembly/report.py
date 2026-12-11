"""Verify matched conditions and collect both submissions and the cruise control."""
import json
import sys
from pathlib import Path

judge, output = map(Path, sys.argv[1:])
arms = {name: json.loads((judge / f"{name}.json").read_text())
        for name in ("method", "api", "baseline")}
expected = [row["scene"] for row in arms["baseline"]]
assert len(expected) == 12
for name, rows in arms.items():
    assert [row["scene"] for row in rows] == expected
    for row in rows:
        m = row["metrics"]
        checks = [m["minimum"] >= .025, m["zError"] <= .05, m["tilt"] < 80 * 3.141592653589793 / 180,
                  m["band"] >= .9, m["alignment"] >= .8, m["travel"] >= .12]
        assert row["pass"] == all(checks)
        assert len(row["trace"]) == 50
    print(name, sum(r["pass"] for r in rows), "of 12")
    for key in ("minimum", "band", "alignment", "travel", "zError"):
        print(key, min(row["metrics"][key] for row in rows), max(row["metrics"][key] for row in rows))
with output.open("x", encoding="utf-8") as file:
    json.dump(arms, file, separators=(",", ":"), allow_nan=False)
