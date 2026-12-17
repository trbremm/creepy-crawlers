"""Offline labels only. Regenerate the standalone flight pilot."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import json
import subprocess
import numpy as np

HERE = Path(__file__).resolve().parent


def train():
    prior = (HERE.parent/"pursuit/pilot.cjs").read_text(encoding="utf8")
    prefix, boundary, _ = prior.partition("function makePilot(")
    assert boundary and "bias" not in prefix
    prefix = prefix.replace("pursuit/train.py", "flight_school/train.py")
    source = prefix + (HERE/"pilot.tpl").read_text(encoding="utf8")
    rng = np.random.default_rng(263)
    n = 2048
    p = rng.random(n)
    p[:n//2] = np.arange(n//2) % 2
    cue = rng.uniform(-1, 1, (n, 2))
    flow = rng.uniform(-.6, .6, (n, 2))
    height = rng.uniform(.08, .32, n)
    memory = rng.uniform(-.2, .2, (n, 2))
    ports = list(zip(p.tolist(),cue.tolist(),flow.tolist(),height.tolist(),memory.tolist()))
    script = source + """
const ports=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(ports.map(args=>Array.from(traceMotor(...args)))));
"""
    raw = subprocess.check_output(["node", "-e", script], input=json.dumps(ports).encode())
    x = np.asarray(json.loads(raw))
    # Previous pilot's unclipped requests. Read stored compensation before this tick's write.
    drift = (1-p[:,None])*flow
    drive = p[:,None]*cue*[.98,.46] - 1.6*drift + memory
    y = np.c_[drive, 10*(.20-height), -12*drift]
    weights = np.linalg.lstsq(x, y, rcond=1e-10)[0]
    print("Maximum training errors",np.abs(x@weights-y).max(axis=0))
    pilot = source.replace("/*HEADS*/null",json.dumps(weights.T.tolist()))
    (HERE/"pilot.cjs").write_text(pilot, encoding="utf8", newline="\n")


if __name__ == "__main__":
    train()
