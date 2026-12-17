"""Run both dusk treatments on disposable copies of room five."""
import json
from pathlib import Path
import subprocess
import sys
from mendel import lumen
from .dreamscape import ROOT, put, worker_command


def dusk(folder, corners=False):
    prior = json.loads((folder/"pre-dusk.json").read_bytes())
    boards = {"lumen": lumen.grow(lumen.write())}
    cmd = worker_command(boards, "dusk")
    terrain = "imu" in prior["sample"]
    trials = []
    for seed in ((171222,) if corners else (171222, 181222, 191222)):
        query = dict(boards=boards, prior=prior, terrain=terrain, seed=seed, corners=corners)
        raw = subprocess.check_output(cmd, cwd=ROOT, timeout=300,
                                      input=json.dumps(query, allow_nan=False).encode())
        trials.append(json.loads(raw))
    put(folder/("corners.json" if corners else "dusk.json"), json.dumps(trials, indent=2))


if __name__ == "__main__":
    dusk(Path(sys.argv[1]), "--corners" in sys.argv)
