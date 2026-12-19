"""Single return-wave intervention and optional embodied forks."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pandora.kraken_grove import world, ROOT

data = ROOT / "kraken/results/wave-v1"


def swim(i):
    subprocess.run(["node", "kraken/routes.mjs", data, "wave", str(i)], cwd=ROOT, check=True)


if __name__ == "__main__":
    data.mkdir(exist_ok=True)
    source = data.parent / "grove-v1"
    (data / "genomes.json").write_bytes((source / "genomes.json").read_bytes())
    host = json.loads((source / "genome.json").read_bytes())
    host["version"] = 15
    (data / "genome.json").write_bytes((json.dumps(host, indent=2) + "\n").encode())
    (data / "worlds.json").write_bytes((json.dumps([world(4, 105)]) + "\n").encode())
    subprocess.run(["node", "cajal/grove.mjs", data, "wave"], cwd=ROOT, check=True)
    if "--swim" in sys.argv:
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(swim, range(3)))
