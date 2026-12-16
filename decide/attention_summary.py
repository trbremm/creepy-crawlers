"""Read saved runs without torch. Each seed has equal weight."""
import json
import os
from pathlib import Path
import numpy as np

data = json.loads((Path(__file__).parent/"results"/os.environ.get("GATE_RUN","attention_gates")/"evaluation.json").read_text())
for kind in ("volume","shelf","mlp","attention","spatial"):
    rows = [r for r in data["bench"] if r["kind"]==kind]
    live = [r for r in data["live"] if r["kind"]==kind]
    print(kind,"pass",sum(r["passes"] for r in rows),"us",round(np.median([r["us"] for r in rows]),1))
    for src in ("clean","cut"):
        a = np.array([r[src]["rmse"] for r in rows])
        print(src, a.round(3).tolist(), "mean",a.mean(0).round(3))
    for m in (.5,1,2,3):
        tests = [t[src] for r in rows for t in r["tests"] if t["m"]==m for src in ("meadow","synthetic")]
        print(m,"worst",round(np.max([t["rmse"] for t in tests]),4),
              round(np.min([t["agree"] for t in tests]),4))
    if live:
        points = np.array([r["values"]["points"] for r in live])
        print("points by body/start",points.mean(1).round(3),"mean",round(points.mean(),3),
              "caught",sum(sum(r["values"]["caught"]) for r in live),
              "starved",sum(sum(r["values"]["starved"]) for r in live))
