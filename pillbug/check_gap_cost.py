"""Check the paired #461 traces. Run against saved evidence or a fresh audit."""
import json
import math
from pathlib import Path
import sys

path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("gap-cost-461.jsonl")
rows = list(map(json.loads, path.read_text().splitlines()))
assert len(rows) == 108
seen = set()
for flat, motor in zip(rows[:54], rows[54:], strict=True):
    assert flat["cost"] == "flat" and motor["cost"] == "motor"
    assert not flat["failure"]
    assert all(flat[k] == motor[k] for k in ("ratio","fixture","seed","avoid","mirror"))
    key = (round(motor["ratio"], 2), motor["fixture"], motor["avoid"], motor["mirror"])
    assert key not in seen
    seen.add(key)
    f = motor["failure"]
    assert bool(f) == (not motor["avoid"] and motor["ratio"] < 1)
    if f:
        stone = f["stone"]
        gaps = [math.dist(f[k]["xy"],stone["position"]) - (stone["radius"] + .036)
                for k in ("previous","at","flat")]
        assert gaps[0] >= -1e-8 > gaps[1] and gaps[2] >= -1e-8
        assert math.isclose(-gaps[1], f["penetration"], abs_tol=1e-15)
        assert f["at"]["t"] == f["flat"]["t"]
        print(key, f["tick"], "previous, motor, flat clearance (nm)",
              [round(g*1e9,3) for g in gaps])
assert seen == {(r,f,a,m) for r in (.85,.98,1.05,1.30,1.80,2.40) for f in (23,71,121)
                for a,m in ((True,False),(True,True),(False,False))}
