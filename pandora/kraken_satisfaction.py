"""Grow a reward organ on the existing free-swimmer route."""
import sys
import subprocess
from .cajal_swim import observers, ROOT
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .kraken_forecast import run, save, design

GOAL = "Yes, do it"
BRIEF = "Let familiar swimming success become less rewarding and have Cajal investigate."


def grow(out):
    folder = Path(out).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    save(folder, 'request', {**design(GOAL, True), 'operation': 'pandora/kraken_satisfaction.py',
         'organ': 'satisfaction', 'brief': BRIEF,
         'test': 'Compare saturation, later posture and travel against the parent and a matched dose.'})
    genome = run('-e', "console.log(JSON.stringify(require('./mendel/kraken_satisfaction.cjs').genome))")
    save(folder, 'genome', genome)
    with ThreadPoolExecutor(max_workers=3) as pool:
        def assay(angle):
            return run('kraken/satisfaction.mjs', folder / 'genome.json', str(angle))
        angles = [0, .37, -.61, .19, -.48, .82, .296, -.745, .533]
        rows = list(pool.map(assay, angles))
    save(folder, 'results', rows)
    inspect(folder)


def inspect(folder):
    groups = observers((11, 29, 47))
    readings = subprocess.check_output(
        ['node', 'cajal/satisfaction.mjs', folder / 'windows.json'], cwd=ROOT,
        input=json.dumps(groups).encode())
    save(folder, 'observations', json.loads(readings))


if __name__ == '__main__':
    grow(sys.argv[1])
