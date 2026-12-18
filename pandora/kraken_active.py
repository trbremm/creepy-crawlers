"""Run offline development, selection and independent testing."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import json
from .kraken_forecast import design, save, ROOT

GOAL = "Evolve a free Kraken until active sensory-dependent behavior is observed."


def run(folder, job, seed=0):
    subprocess.run(['node','kraken/active.mjs',folder,job,str(seed)],check=True,cwd=ROOT)


def grow(folder):
    folder.mkdir(parents=True,exist_ok=False)
    save(folder,'request',{**design(GOAL, True),'operation':'pandora/kraken_active.py',
         'organ':'motor mantle','test':'Sustained sensory-dependent contact with new food placements'})
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda seed:run(folder,'evolve',seed),[11,29,47]))


def repeat(folder):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda seed:run(folder,'repeat',seed),[11,29,47]))


def verify(folder):
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda i:run(folder,'test',i),range(7)))


if __name__=='__main__':
    out = Path(sys.argv[1]).resolve()
    grow(out)
    repeat(out)
    verify(out)
    run(out,"fork")
