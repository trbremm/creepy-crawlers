"""Regression assertions over the stored traces, after run.py replays them."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/(name+".json")).read_text(encoding="utf8"))


fixed = read("fixed")
assert len(fixed) == 12
for row in fixed:
    for stage in ("start", "after"):
        actual = row["live"][stage]
        expected = row["prior"][stage]
        assert max(abs(a-b) for a,b in zip(actual,expected)) < .01
        assert abs(actual[2]-expected[2]) < 1e-5
        assert abs(row["cut"][stage][2]-expected[2]) > .05
for hunger in (0,1):
    for height in (.16,.20,.24):
        pair = [r for r in fixed if r["input"]["hunger"]==hunger and r["input"]["height"]==height]
        left,right = [r["live"]["start"] for r in pair]
        assert left[1]*right[1] < 0 and abs(left[1]+right[1]) < .01
        assert abs(left[0]-right[0]) < .01

vertical = read("vertical")
assert len(vertical) == 6
for row in vertical:
    distance = abs(row["flight"]["finalHeight"]-.20)
    if row["arm"] == "cut":
        assert distance > .03
    else:
        assert distance < .001

for name in ("live","prior"):
    data = read(name)
    print(name,data["summary"]["visual"],"lost with open gate",data["gateOnly"])
    assert data["qualified"]
steer = read("steer")
assert len(steer) == 12 and not any(r["pass"] for r in steer)
edges = read("edges")
assert not edges["food"]["safe"] and not edges["sated"]["pass"]
assert edges["reject"]["pass"]
print("Matched motor, cut, altitude, and API expectations.")
