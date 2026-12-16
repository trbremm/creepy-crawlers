"""Use unmodified arena and worker-01 neighbours. Write new results only."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

base = Path('../results/20261212/worker-01')
for name in ['s1','s2','s3','reference']:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for file in ('sensor.cjs','pilot.cjs'):
            shutil.copy(base/file,folder/file)
        shutil.copy(base/'cadence.cjs' if name=='reference' else Path(name+'.cjs'),folder/'cadence.cjs')
        (folder/'NOTES.md').write_text(name+' with worker-01 neighbours')
        result = subprocess.run([sys.executable,'../benchmark.py','score',tmp,'fresh.json',name+'.json'],
                                check=True,stdout=subprocess.PIPE)
        Path(name+'.txt').write_bytes(result.stdout)
        print(name, result.stdout.decode().splitlines()[-1],flush=True)
