"""Check recorded actions independently and run fixed-span references."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from volumes.grain import Grain

data = HERE/"strip"
rows = json.loads(gzip.decompress((data/"traces.json.gz").read_bytes()))
board = json.loads((data/"board.json").read_bytes())
live = [r for r in rows if r["mode"]=="live"]
assert len(live)==24
scores = {}


def submit(label, counts):
    wrong = sum(a for a,b in counts)
    listens = sum(b for a,b in counts)
    scores[label] = dict(wrong=wrong, listens=listens, cost=wrong+.25*listens)


def fixed(row, span):
    # Same motor sheet, same seed, one fluctuation per listen.
    brain = Grain(board,row["seed"])
    length = row["length"]
    n = wrong = 0
    for lap in range(30):
        demand = np.array([.90,.20] if row["need"] == 0 else [.20,.90])
        slopes = [row["side"]*(-1 if 10<=lap<22 and x>=row["split"] else 1)
                  for x in range(length)]
        for x in range(0,length,span):
            direction = int(np.sign(brain.impulse(demand,slopes[x])[0]))
            n += 1
            for sign in slopes[x:x+span]:
                delta = sign*direction
                demand -= np.array([.035*delta, -.035*delta])
                wrong += int(delta != 1-2*row["need"])
    return wrong,n


for r in rows:
    for lap,events in enumerate(r["runs"]):
        x = 0
        for e in events:
            assert x == e["start"] and e["elapsed"] == e["span"]
            assert np.sign(e["request"][0]) == e["allowed"] == e["delivered"]
            flags = [e["delivered"]*r["side"]*(-1 if 10<=lap<22 and t>=r["split"] else 1)
                     for t in range(x,x+e["elapsed"])]
            assert flags.count(2*r["need"]-1)==e["wrong"]
            assert np.allclose(e["change"],np.array([.035,-.035])*sum(flags))
            if e["prediction"] is not None:
                assert abs(np.linalg.norm(np.subtract(e["change"], e["prediction"]))-e["error"])<1e-10
            x += e["elapsed"]
        assert x == r["length"]

for mode in ("live","single","keep"):
    submit(mode,[(sum(e["wrong"] for e in run),len(run))
                 for r in rows if r["mode"]==mode for run in r["runs"]])
for span in range(1,12):
    submit(str(span),[fixed(r,span) for r in live])
assert scores["single"] == scores["1"]
matched = lambda r,i: [e["span"] for e in r["runs"][i]] == [r["split"],r["length"]-r["split"]]
scores["recovery"] = dict(
    shortened=sum(r["runs"][11][0]["span"] < r["runs"][10][0]["span"] for r in live),
    exact=[sum(matched(r,i) for r in live) for i in range(10,22)],
    last_changed_wrong=sum(e["wrong"] for r in live for e in r["runs"][21]))
print(scores)
if "--save" in sys.argv:
    (HERE/"scores.json").write_text(json.dumps(scores,indent=2)+"\n",encoding="utf8")
else:
    assert scores == json.loads((HERE/"scores.json").read_bytes())
