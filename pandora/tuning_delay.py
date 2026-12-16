"""Paired time intervention. No changes to the previously fitted readers."""
import json
from pathlib import Path
import sys
import numpy as np
from .tuning import block, grow, report


def sweep(folder):
    results = []
    for seed in range(1,4):
        data = json.loads((folder/f"seed-{seed}.json").read_bytes())
        if not data["shared"]:
            raise ValueError("Expected the shared input experiment")
        board = grow(data["selected"]["dna"])
        row = {}
        for delay in (.1,.3,.6,1.5):
            rng = np.random.default_rng(314159)
            x = np.vstack([block(board,rng,["both"],delay)["both"] for _ in range(12)])
            row[str(delay)] = report(data["heads"]["both"],x[:,:16])
            row[str(delay)]["rest_reader"] = report(data["heads"]["rest"],x[:,:16])["accuracy"]
        results.append(row)
    (folder/"delays.json").write_text(json.dumps(results),encoding="utf8")
    for key in results[0]:
        print(key,np.mean([r[key]["accuracy"] for r in results],axis=0),
              np.mean([r[key]["rest_reader"] for r in results],axis=0))


if __name__=="__main__":
    sweep(Path(sys.argv[1]))
