"""Audit the archived replay and tabulate paired differences by seed."""
import json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1] / 'log/2026-12-19'
data = [json.loads(line) for line in (root/'0128-onset.jsonl').read_text().splitlines()]
assert [x['seed'] for x in data] == [543,544,545,*range(600,612)]
for file, end in [('0054-short.json',2), ('0054-voronoi.json',3)]:
    for old,new in zip(json.loads((root/file).read_text()),data[:3],strict=True):
        for a,b in zip(old['trials'][1:],new['rows'][:2],strict=True):
            assert a['delay_left']==b['delay']
            assert a['first']==b['order'][:5]
            assert a['band'][1]==sum(b['live'][1:end])
            assert a['band'][3]==sum(b['sync'][1:end])

for part in (data[:3],data[3:]):
    print('Seeds',len(part))
    for k in range(8):
        arms=[record['rows'][k] for record in part]
        first=arms[0]
        live=np.array([r['live'] for r in arms])
        sync=np.array([r['sync'] for r in arms])
        assert (live[:,0]==20).all() and (sync[:,0]==20).all()
        delta=live[:,2]-sync[:,2]
        onset=np.array([r['onset'] for r in arms])
        print(first['sign'],int(first['clear']),first['delay'],
              live[:,1:].sum(0),sync[:,1:].sum(0),
              'late+',sum(delta>0),'crossed',((onset>0)&(onset<=24)).sum(),onset.size,
              'last',onset.max())
        if k<2:
            reset=[x['rows'][k+2] for x in part]
            erased=np.array([r['live'][2]-r['sync'][2] for r in reset])
            print('attenuation',delta-erased)
            mask=np.array([np.isin(x['eligible'],x['bands'][k]) for x in part])
            print('median band vs rest',np.median(onset[mask]),np.median(onset[~mask]))
        if k<4:
            def at68(x,arm,prefix):
                band=x['bands'][int(arm['delay']>0)]
                return sum(site in band and 24<t<=68 for site,t in
                           zip(arm[prefix+'order'],arm[prefix+'times'],strict=True))
            print('clock',k,[sum(at68(x,x['rows'][k],prefix) for x in part)
                             for prefix in ('','sync_')])
    for k in range(2):
        pairs=[x['cuts'][k] for x in part if x['cuts'][k]]
        scores=np.array([p['scores'] for p in pairs])
        print('cuts',k,len(pairs),'mean abs age gap',np.mean([abs(p['ages'][0]-p['ages'][1]) for p in pairs]))
        for lag,results in enumerate(scores.transpose(1,2,0),3):
            a,b,c,d=results
            print(lag,'mean',results.mean(1).round(6),'beats bare, selective, both',
                  sum(a>d),sum(b<c),sum((a>d)&(b<c)&(a>b)))
