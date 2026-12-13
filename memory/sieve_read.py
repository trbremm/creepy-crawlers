"""Read saved runs. Post hoc questions, no tuning."""
import json
from pathlib import Path
import numpy as np

def load(name):
    return json.loads((Path(__file__).parent/'results'/('sieve_'+name+'.json')).read_text())

for seed,row in enumerate(load('bridge'),1):
    def alarm(k):
        return np.array(row[k]['energy'])<row[k]['threshold']
    print('assembly',seed,'joint calibration, rain, dry, high',
          (alarm('-1/0')&alarm('1/0')).sum((0,2)))
    for k,v in row.items():
        y=np.diff(v['blank_pulse'],axis=0)[0]
        print(k,v['hits'],'pulse minus blank',y[[3,11,20,29]].round(3))
    d=load(f'{seed}_8')
    for k in ('straight','one','plain','ideal_return','cascade'):
        v=d[k]
        print(k,'wave rms',np.mean(np.square(v['wave0.3'][-64:]))**.5,
              'gap minus wave', (np.array(v['gap0.3'])-v['wave0.3'])[96:116].round(3))

runs=load('code')['runs']
for name in runs[0]['codes']:
    print(name,[sum(r['codes'][name][m]['bits'] for r in runs)
                for m in runs[0]['codes'][name]])
for name in ('continue','stop','bias'):
    t=np.concatenate([r['rain'][name+'_first'] for r in runs])
    print(name,(t<34).sum(),np.median(t))
for seed,r in zip((143,271,509),runs):
    # New question after coding: were both sensors high on tick 317?
    rng=np.random.default_rng(seed)
    a,b,c=[rng.integers(0,2,d) for d in (8,13,9)]
    x=rng.integers(0,2,8192)
    y=x^a[np.arange(len(x))%8]
    assert np.array_equal(x^y,(1-x)^(1-y))
    j=317
    print(seed,j,'relation',x[j]^y[j],'both high on original and complemented pair',
          x[j]&y[j],(1-x[j])&(1-y[j]))
    print('ambiguous positions in first eight',np.flatnonzero(x[:8]==y[:8]))
    z=np.random.default_rng([seed,39]).integers(2,size=(64,160))
    print('straight all-zero windows in steady rain',int((z[:,-32:].sum(1)==0).sum()))
