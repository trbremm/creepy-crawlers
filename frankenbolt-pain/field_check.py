"""Cross-language check on both ordered fields at the founder sites."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from volumes.pain import sample

sites = json.loads((root/"frankenbolt-grain/strip/board.json").read_bytes())["volume"]["geometry"]["xyz"]
js = """
const f = require('./resonant-volume/field.js').field()
const {sites, phases, mode} = JSON.parse(require('fs').readFileSync(0,'utf8'))
console.log(JSON.stringify(phases.map(t=>sites.map(([x,y])=>f(x,y,t,mode)))))
"""
phases = [-.21,-.20,0.,.20,.21]
for mode in ("RG","GR"):
    ref = json.loads(subprocess.check_output(["node","-e",js],cwd=root,text=True,
                     input=json.dumps(dict(mode=mode,sites=sites,phases=phases))))
    x,y = np.array(sites)[:,:2].T
    error = np.max(np.abs(np.array(ref)-[sample(x,y,t,mode) for t in phases]))
    print(mode, error)
    assert error < 1e-12
