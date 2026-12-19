"""Run python -B -m pandora.inward_swim. Compare frozen growth laws."""
import json
import sys
from pathlib import Path
import subprocess
from mendel.ink_inward import arms

ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    data=arms('--small' in sys.argv)
    assert arms()==json.loads((ROOT/'docs/kraken/inward.json').read_text())
    subprocess.run(['node','kraken/inward.mjs'],cwd=ROOT,input=json.dumps(data).encode(),check=True)
