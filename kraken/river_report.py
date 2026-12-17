"""Cross frozen river channel counts with measured Kraken probe responses offline."""
import json
from pathlib import Path
from statistics import mean


source = '334b233538752a904de03bf5f99e9c8432009275'
results = Path('kraken/results')
rivers = json.loads((results/'river-counts.json').read_bytes())
assert len(rivers)==82
rows = json.loads((results/'river.json').read_bytes())

def address(r, site, split):
    sign = 1 if r['fit'][0][site]>=r['fit'][1][site] else -1
    return .5+sign*(r[split][0][site]-r[split][1][site])/512

def profile(r):
    a = [address(r, i, 'test') for i in [0,1]]
    pick = max([0,1], key=lambda i:address(r,i,'fit'))
    return [*a,a[pick]]

def avg(traces):
    return [mean(col) for col in zip(*traces)]

def curve(r):
    a = 1 if r['src']==4 else -1
    return [a*(left-right) for left,right in r['path']]

def summarize(group):
    trials=[t for r in group for t in r['trials']]
    return dict(curve=avg([curve(r) for r in group]),
        firstReverse=[next((n+1 for n,v in enumerate(curve(r)[12:]) if v<0),None) for r in group],
        modes={m:dict(loss=mean(t[m]['loss'] for t in trials),
            torque=mean(abs(t[m]['torque']) for t in trials),
            positive=sum(t[m]['torque']>1e-12 for t in trials),
            changed=sum(abs(t[m]['torque'])>1e-12 for t in trials),
            lateral=max(abs(t[m]['lateral']) for t in trials)) for m in ['open','equal','pool','swap']},
        count=len(trials))

out={'source':source,'kraken':{},'cross':{}}
for kind in dict.fromkeys(r['kind'] for r in rows):
    group=[r for r in rows if r['kind']==kind]
    res=out['kraken'][kind]=summarize(group)
    print(kind, [round(res['curve'][k],4) for k in [0,3,11,12,17,23]],res['firstReverse'])
    if kind=='glands':print(res['modes'],res['count'])
loss=out['kraken']['glands']['modes']
for label,group in [('all',rivers),('merged',[r for r in rivers if r['fit'][1][1]>128]),
                    ('other',[r for r in rivers if r['fit'][1][1]<=128])]:
    accuracy=avg([profile(r) for r in group])
    # Cross every balanced Kraken pair with every channel in both address orientations.
    # After orientation balancing the two conditional mistake rates are equal.
    mse=[p*loss['equal']['loss']+(1-p)*loss['swap']['loss'] for p in accuracy]
    out['cross'][label]=dict(histories=len(group),accuracy=accuracy,mse=mse)
    print(label,len(group),accuracy,mse)
switch=json.loads((results/'river-switch.json').read_bytes())
out['switch']={mode:[[mean(r[k]['mse'] for r in switch if r['mode']==mode and r['site']==site)
                       for k in ['before','frozen','adapted']] for site in [0,1]]
               for mode in ['glands','fixed']}
(results/'river-summary.json').write_text(json.dumps(out,indent=2)+'\n')
Path('docs/kraken/river-data.js').write_text('const riverData='+json.dumps(out,separators=(',',':'))+';\n')
