"""Develop a timing-sensitive Kraken and test it offline."""
from pathlib import Path
import json
import subprocess
import sys
from .cajal_swim import ROOT

def run(folder,job,seed=0):
    subprocess.run(['node','kraken/routes.mjs',folder,job,str(seed)],check=True,cwd=ROOT)

def grow(folder):
    folder.mkdir(parents=True,exist_ok=False)
    g=dict(version=1,parent=json.loads((ROOT/'kraken/results/rhythm-v1/genome.json').read_bytes()),
           periods=[5,7],orders=[1,1],persist=.997,rate=1,gain=40)
    (folder/'genome.json').write_text(json.dumps(g,indent=2)+'\n')
    run(folder,'pilot')

if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    out=Path(sys.argv[1]).resolve()
    grow(out)
    run(out,'joint')
    run(out,'linear')
    def panel(i):
        for job in ['panel','clock','stack','school','late','fresh','valve','majority','lastBlock','jitter','stress','beat','wider']:
            run(out,job,i)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(panel,range(3)))
    run(out,'show')
    subprocess.run([sys.executable,'kraken/routes_audit.py',out],check=True,cwd=ROOT)
