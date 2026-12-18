"""Check live matched controls and summarize Cajal pressure exposures."""
from pathlib import Path
import json
from statistics import mean
import sys


def load(folder):
    rows = {}
    bodies = []
    for i in range(3):
        data = json.loads((folder/f"body{i}.json").read_bytes())
        assert data["blank"]["delta"]["motor"]["rms"] > 0
        panel = {r["mode"]: r for r in data["rows"]}
        bodies.append(panel)
        live = panel["live"]
        assert live["mixing"]["interaction"] > 1e-6 > live["mixing"]["straight"]
        cut = panel["noTastePressure"]["delta"]
        for key in ("signal", "cortex", "motor", "joints"):
            assert cut[key]["first"] == live["firstError"] + 1
        for arm,r in panel.items():
            assert len(r["timeline"]) == 4 and r["ticks"] == 964
            assert abs(1 + r["absorbed"] - r["spent"] - r["final"]) < 1e-8
            rows.setdefault(arm, []).append(r)
    print(folder, "saturated %, local slope, meals by body, mean expenditure")
    for mode,group in rows.items():
        assert len(group) == 3
        print(mode, round(100*mean(r["saturation"] for r in group),2),
              round(mean(r["localSlope"] for r in group),5),
              [r["meals"] for r in group],round(mean(r["spent"] for r in group),4))
    return bodies


if __name__ == "__main__":
    a,b=map(load,map(Path,sys.argv[1:]))
    for first,second in zip(a,b):
        for x,y in [(first["live"],second["noShunt"]),
                    (first["noPressure"],second["noPressure"]),
                    (second["live"],second["replay"])]:
            for field in ("timeline","spent","localSlope","saturation","signal"):
                assert x[field]==y[field]
