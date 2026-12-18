"""Offline development and a read-only Cajal session."""
from .cajal_swim import observers, ROOT
import json
import subprocess
import sys

def main(folder):
    folder.mkdir(parents=True,exist_ok=False)
    genome=dict(version=1,gain=.1,parent=json.loads((ROOT/'kraken/results/active-v1/genome.json').read_bytes()))
    (folder/'genome.json').write_text(json.dumps(genome,indent=2)+'\n')
    groups=observers([11,29,47])
    from concurrent.futures import ThreadPoolExecutor
    def swim(index):
        subprocess.run(['node','kraken/material.mjs',folder,str(index)],cwd=ROOT,
                       input=json.dumps(groups).encode(),check=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(swim,range(3)))

if __name__=='__main__':
    from pathlib import Path
    main(Path(sys.argv[1]).resolve())
