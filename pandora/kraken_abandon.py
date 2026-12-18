"""Replay v8 at paired scarcity forks with Cajal disconnected from decisions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from .kraken_routes import ROOT, run


def grow(folder, version=8):
    folder.mkdir(parents=True, exist_ok=False)
    assert version in (8, 9, 10)
    genome = json.loads((ROOT/'kraken/results/forage-v1/genome.json').read_bytes())
    genome["version"] = version
    (folder/'genome.json').write_text(json.dumps(genome, indent=2)+'\n')
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder, 'abandon', i), range(3)))
        if version >= 9:
            list(pool.map(lambda i: run(folder, 'billReplay', i), range(3)))


if __name__ == '__main__':
    grow(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv)>2 else 8)
