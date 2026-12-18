"""Grow a Kraken with untrained taste prediction contacts and test omission."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from .kraken_routes import ROOT, run


def grow(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT/'kraken/results/forage-v1/genome.json').read_bytes())
    genome["version"] = 11
    (folder/'genome.json').write_text(json.dumps(genome, indent=2)+'\n')
    with ThreadPoolExecutor(3) as pool:
        for job in ('omission', 'silentLong', 'ghost'):
            list(pool.map(lambda i: run(folder, job, i), range(3)))
    run(folder, 'missingGrip', 2)


if __name__ == '__main__':
    grow(Path(sys.argv[1]).resolve())
