import json, gzip
from pathlib import Path
import numpy as np

def compare(folder):
    earlier=folder.parent/'frankenbolt-harmonics'
    rows=[]
    for seed in (11,29,47):
        with gzip.open(folder/f'{seed}.json.gz') as f:
            data=json.load(f)
        rows.extend(data['tests'])
    for key in ('shifted','ringPhase','projectedPhase','projected','ring','restored'):
        values=np.array([r[key] for r in rows])*1000
        print(key, 'median peak mm/s',np.median(values),'max',max(values))
    print('stem stronger',sum(r['shifted']>r['ringPhase'] for r in rows),'of',len(rows))
    for p in (earlier,folder):
        results=json.loads((p/'results.json').read_bytes())
        for key in ('future_error','past_error'):
            values=np.array([r[key] for r in results.values()])
            print(p.name,key,values,'pooled',np.sqrt(np.mean(values**2)))
        print('peak separation mm',max(r['peak_separation_mm'] for r in results.values()))

if __name__=='__main__':compare(Path(__file__).resolve().parent)
