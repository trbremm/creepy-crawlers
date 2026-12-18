"""Replay the same camera movements with a different sheet only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
from .escher_track_pairs import exposures, observe, escher_track


def compare(seed):
    _,_,frames,truth = exposures()
    report = []
    for depth,lateral,ticks in [(3,True,4),*product((3,5),(False,True),(6,))]:
        gene = escher_track.write(seed,depth,lateral,ticks)
        results = observe(gene,frames,paired=True,register=True)['result'][1::2]
        errors = []
        scores = [0]*4
        for i,(pair,target) in enumerate(zip(results,truth,strict=True)):
            if all(pair) and [p['seen'] for p in pair]==target:
                scores[i%4]+=1
            else:
                errors.append(dict(index=i,target=target,outputs=pair))
        print(seed,depth,lateral,ticks,scores,flush=True)
        report.append(dict(seed=seed,depth=depth,lateral=lateral,ticks=ticks,
                           scores=scores,errors=errors))
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,required=True)
    folder = parser.parse_args().folder
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(compare,(11,29,47)))
    (folder/'depth.json').write_text(json.dumps(rows,indent=2),'utf8')
