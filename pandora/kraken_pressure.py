"""Grow a pressure-coupled Kraken and run paired offline Cajal probes."""
import sys
import subprocess
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .kraken_routes import ROOT, run


def grow(folder, version=12):
    assert version in (12, 13)
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT/'kraken/results/omission-v1/genome.json').read_bytes())
    genome["version"] = version
    (folder/'genome.json').write_text(json.dumps(genome, indent=2)+'\n')
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder, 'pressure', i), range(3)))
    subprocess.run(['node','cajal/pressure_wave.mjs',folder],cwd=ROOT,check=True)


if __name__ == '__main__':
    grow(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv)>2 else 12)
