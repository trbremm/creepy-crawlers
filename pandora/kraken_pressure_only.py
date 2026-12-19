"""Offline pressure-only sheet assay. Generates fixed mobility variation."""
import json
from pathlib import Path
import random
import subprocess
import sys


def grow(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genomes=[]
    for seed in (11,29,47):
        r=random.Random(seed)
        genomes.append(dict(version=1,mobility=[r.uniform(.88,1.12) for _ in range(8)]))
    (folder/"genomes.json").write_text(json.dumps(genomes,indent=2)+"\n")
    for args in ([],["restart"]):
        subprocess.run(["node","cajal/pressure_only.mjs",folder,*args],check=True)


if __name__=="__main__":
    grow(Path(sys.argv[1]).resolve())
