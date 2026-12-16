"""Post hoc interventions. Same learned field, different protection or missing traces."""
from pathlib import Path
import sys
import json
import gzip
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from pandora.rare_play import fork,test,probe,ROOT_DIR,addresses
from pandora.rare import SEEDS

archive = json.loads(gzip.decompress((ROOT_DIR/"forks.json.gz").read_bytes()))
results = {}
for seed in SEEDS:
    b,env = fork(seed,"both")
    record = next(r for r in archive if r["seed"]==seed and r["arm"]=="both")
    assert probe(b,env)==record["probe"]
    kept = test(b,env)
    erased = test(b,env,True)
    twin,env = fork(seed,"both",True)
    shifted = test(twin,env)
    results[seed] = dict(keep=kept,erase=erased,swap=shifted,
                         retained=[len(k) for k in addresses(twin,env)])
for name in ("keep","erase","swap","retained"):
    print(name,np.sum([row[name] for row in results.values()],axis=0))
for seed,row in results.items():
    if row["keep"][0]-row["swap"][0]>10:
        print(seed,row)
(here/"controls.json").write_text(json.dumps(results,indent=2)+"\n")
