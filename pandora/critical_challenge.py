"""Fresh fixed-input probes with intervals a single tick apart."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from .critical import execute, dna, save


def run(folder):
    folder=Path(folder)
    data=json.loads((folder/"evidence.json").read_bytes())
    board=dna.grow(dna.write())
    cases=[row for row in data["rows"] if row["gain"] in (1.28,1.5)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        groups=pool.map(lambda i:execute(dict(board=board,challenge=cases[i:i+8])),range(0,len(cases),8))
        results=[r for group in groups for r in group]
    save(folder/"challenge.json",results)
    for gain in [1.28,1.5]:
        for width in [5,9,14]:
            trials=[r for r in results if r["gain"]==gain and r["pair"][0]==width]
            print(gain,width,{k:sum(r[k] for r in trials) for k in ("local","uniform","shuffled","flat")})


if __name__=="__main__":
    run(sys.argv[1])
