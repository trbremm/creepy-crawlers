"""Run live Kraken learning with independent offline observers."""
from .cajal_swim import observers, ROOT
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
import sys

def main(folder):
    folder.mkdir(parents=True,exist_ok=False)
    genome=dict(version=1,seed=11,rate=.8,explore=.48,activity=.18,
                parent=json.loads((ROOT/'kraken/results/material-v1/genome.json').read_bytes()))
    (folder/'genome.json').write_text(json.dumps(genome,indent=2)+'\n')
    groups=observers([11,29,47])
    def swim(index):
        subprocess.run(['node','kraken/rhythm.mjs',folder,str(index)],cwd=ROOT,
                       input=json.dumps(groups).encode(),check=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(swim,range(3)))

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
