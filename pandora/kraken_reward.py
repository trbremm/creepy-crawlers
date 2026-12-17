"""Grow a reward organ on the existing free-swimmer route."""
import sys
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .kraken_forecast import run, save, design

GOAL = "Let's add a gland to reward swimming"


def grow(out, version=2):
    folder = Path(out).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    save(folder, 'request', {**design(GOAL, True), 'operation': 'pandora/kraken_reward.py',
         'organ': 'swim reward', 'test': 'Persistent mass travel with blocked and constant dose controls.'})
    key = "genome" if version == 2 else "first"
    genome = run('-e', "console.log(JSON.stringify(require('./mendel/kraken_reward.cjs')." + key + "))")
    save(folder, 'genome', genome)
    with ThreadPoolExecutor(max_workers=3) as pool:
        def assay(angle):
            return run('kraken/reward-test.mjs', folder / 'genome.json', str(angle))
        angles = [0, .37, -.61] + ([.19, -.48, .82] if version == 2 else [])
        rows = list(pool.map(assay, angles))
    save(folder, 'results', rows)


if __name__ == '__main__':
    grow(sys.argv[1], int(sys.argv[2]) if len(sys.argv)>2 else 2)
