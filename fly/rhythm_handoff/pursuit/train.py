"""Distil just the pursuit choice. Run python fly/rhythm_handoff/pursuit/train.py."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import json
import subprocess
import numpy as np

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2] / "playground/highlife"


def train(seed):
    # The existing grow command checks the exact developmental vocabulary and ranges.
    grown = json.loads(subprocess.check_output(["node", LAB/"bench.cjs", "grow", str(seed)]))
    model = grown["model"]
    strengths = sorted(set(np.linspace(0, 1.42, 143).tolist() + [.095, .099, .1, .101, .105]))
    ports = [[h,s] for h in (0,1) for s in strengths]
    script = """
    require('./brain.js');
    const {ports,model}=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
    const brain=HighBrain.create(null,model);
    console.log(JSON.stringify(ports.map(([h,s]) =>
      Array.from(brain.trace([h,s,h,s,h,s,h,s,h]).history))));
    """
    raw = subprocess.check_output(["node", "-e", script], cwd=LAB,
                                  input=json.dumps(dict(model=model,ports=ports)).encode())
    x = np.c_[json.loads(raw), np.ones(len(ports))]
    y = np.array([1 if h and s > .1 else -1 for h,s in ports])
    # Fit a margin on the traces. Scaling sets the sigmoid's gain.
    p = np.linalg.solve(x.T @ x + 1e-8*np.eye(x.shape[1]), x.T)
    w = p @ y
    for _ in range(5000):
        margin = y * (x @ w)
        if margin.min() > .5:
            break
        w += p @ (y*np.maximum(0, 1-margin))
    print(seed, len(y), float(margin.min()), int((margin <= 0).sum()))
    model["weights"] = (w*32).tolist()
    src = (LAB/"brain.js").read_text(encoding="utf8")
    wrap = "((globalThis)=>{\n"+src+"\nreturn globalThis.HighBrain;})({})"
    pilot = (HERE/"pilot.tpl").read_text(encoding="utf8")
    return pilot.replace("/*MODEL*/null",json.dumps(model)).replace("/*VOLUME*/null",wrap)


if __name__ == "__main__":
    for seed, name in [(11,"pilot"),(29,"seed29"),(47,"seed47")]:
        (HERE/(name+".cjs")).write_text(train(seed), encoding="utf8", newline="\n")
