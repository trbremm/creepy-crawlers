"""Read-only forks of a growing Dreamscape checkpoint. Print JSON to stdout."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from .dreamscape import ROOT, roster, worker_command


def probe(path, seed=191217):
    name = "aster_resonance"
    doc = json.loads(path.read_bytes())
    prior = doc["states"][name]
    board = roster(True)[name]
    cmd = worker_command([name], probe=True)
    rows = []
    for i in range(6):
        data = dict(board=board, prior=prior, index=i, seed=seed+i)
        raw = subprocess.check_output(cmd, cwd=ROOT, timeout=300,
                                      input=json.dumps(data, allow_nan=False).encode())
        rows.append(json.loads(raw))
        print(rows[-1]["full"]["room"], file=sys.stderr, flush=True)
    return dict(round=doc["index"], birth_seed=doc["seed"],
                prior_sha256=hashlib.sha256(json.dumps(prior, sort_keys=True).encode()).hexdigest(),
                records=len(prior["memory"]["resonance"]["history"]), rows=rows)


if __name__ == "__main__":
    print(json.dumps(probe(Path(sys.argv[1])), indent=2))
