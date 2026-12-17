"""Check fresh and resumed telemetry against two saved rounds, including final state."""
import json
from pathlib import Path
import subprocess
import sys

from .dreamscape import ROOT, roster, worker_command


def check(folder):
    boards = roster(telemetry=True)
    prior = {}
    for i, name in enumerate(("save-00001", "latest")):
        saved = json.loads((folder/f"{name}.json").read_bytes())
        assert saved["index"] == i+1 and saved["profile"] == "telemetry-v1"
        q = dict(boards=boards, states=prior, index=i, seed=saved["seed"]+i,
                 terrain=True, telemetry=True)
        result = json.loads(subprocess.check_output(worker_command(boards, "link"),
                            cwd=ROOT, input=json.dumps(q).encode(), timeout=300))
        for row in result["stats"].values():
            if "arrival" in row:
                row["arrived"] = int(row["arrival"] is not None)
        assert result["stats"] == saved["stats"] and result["states"] == saved["states"]
        print("Matched", i+1, result["cuts"], flush=True)
        prior = saved["states"]


if __name__ == "__main__":
    check(Path(sys.argv[1]))
