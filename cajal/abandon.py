"""Read-only scoring of paired Kraken records. O old, N new, ? no decision."""
import json
import math
import sys
from pathlib import Path


def score(r):
    path = ""
    for row, cells in zip(r["timeline"], r["cells"], strict=True):
        assert abs(.92 + .08/(1+math.exp(-40*sum(cells))) - row["retention"]) < 1e-12
        if "flow" not in row:
            path += "?"
            continue
        upper = row["flow"][6] - row["flow"][1]
        old = row["edible"] * (-1 if r["change"] else 1)
        path += "O" if upper*old > 0 else "N" if upper*old < 0 else "?"
    assert abs(r["initial"] + r["absorbed"] - r["spent"] - r["final"]) < 1e-8
    results = "".join(row["result"] for row in r["timeline"])
    assert results.count("+") == r["meals"]
    return dict(gate=path, grip=results, meals=r["meals"], spent=r["spent"],
                reserve=r["final"], ticks=r["ticks"], first=path.find("N")+1,
                pair=path.find("NN")+1, meal=results.find("+")+1)


def audit(folder, reference=None):
    scores = {}
    for i in range(3):
        data = json.loads((folder/f"body{i}.json").read_bytes())
        assert len(data) in (24, 5)
        if len(data) == 5:
            ref=json.loads((reference/f"body{i}.json").read_bytes())
            baseline=next(r for r in ref if r["k"]==data[-1]["k"] and r["mode"]=="full" and r["change"])
            assert data[-1]["mode"]=="repeat"
            assert {k:v for k,v in data[-1].items() if k not in ("mode","events")} == {
                k:v for k,v in baseline.items() if k!="mode"}
            data=data[:-1]
        for r in data:
            group = ("late" if r["k"] == [32,40,32][i] else "early")
            group += "-switch" if r["change"] else "-stay"
            row = score(r)
            scores.setdefault(group, {}).setdefault(r["mode"], []).append(row)
            if r["mode"] != "original":
                assert r["initial"] == 1
        for a,b in zip(data[::2],data[1::2]):
            assert a["mode"] == b["mode"] and a["k"] == b["k"]
            x,y = a["timeline"][0], b["timeline"][0]
            assert x["edible"] == -y["edible"] and x["flow"] == y["flow"]
            assert x.get("hits") == y.get("hits")
    for group, panel in scores.items():
        print(group)
        for mode, rows in panel.items():
            assert len(rows) == 3
            print(mode, *(r["gate"]+"/"+r["grip"] for r in rows),
                  sum(r["meals"] for r in rows), sum(r["reserve"]>0 for r in rows))
    return scores


if __name__ == "__main__":
    audit(*map(Path,sys.argv[1:]))
