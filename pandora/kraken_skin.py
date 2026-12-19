"""Grow the v16 sensory experiment from the archived v15 genome."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from .kraken_routes import ROOT, run


def grow(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT / "kraken/results/wave-v1/genome.json").read_bytes())
    assert genome["version"] == 15
    genome["version"] = 16
    (folder / "genome.json").write_text(json.dumps(genome, indent=2) + "\n")
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder, "skin", i), range(3)))


if __name__ == "__main__":
    grow(Path(sys.argv[1]).resolve())
