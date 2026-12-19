"""Aggregate public synthetic records. All denominators count lives, not neurons."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import json

ROOT=Path(__file__).parent/'results'


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def report():
    groups=defaultdict(list)
    for seed in (1213,1327,1451):
        for active in (False,True):
            rows=records(ROOT/f"braid-{seed}{'-active' if active else ''}.jsonl")
            assert len(rows)==len({(r['arm'],r['body']) for r in rows})==14
            for r in rows:
                assert r['seed']==seed and r.get('regulate',False)==active
                groups[active,r['arm']].append(r)
        pooled=records(ROOT/f"pooled-{seed}.jsonl")
        assert len(pooled)==2 and all(r['arm']=='pooled' and r['seed']==seed for r in pooled)
        groups[True,'pooled'].extend(pooled)
    print('Local regulation, variant, moving, tiles, rms, hub loss, sham loss, depth, paired, mean rest shift')
    for key,rs in groups.items():
        assert len(rs)==6
        print(*key,*(round(mean(r[k] for r in rs),6) for k in
            ('moving','tiles','rms','hubLoss','shamLoss','depth','paired')),
            round(mean(x['deformation'] for r in rs for x in r['material']),6))
    live=groups[True,'woven']
    print('Woven sites and layers, minimum and maximum group counts')
    print(min(len(c) for r in live for c in r['communities']),
          max(len(c) for r in live for c in r['communities']),
          min(len(r['layers']) for r in live),max(len(r['layers']) for r in live))
    for k in ('noPhase','straight','uniform','frozen'):
        print(k,'mean paired change',mean(r[k] for r in live))
    print('Body, seed, passive and active moving samples, hub and sham loss')
    for r,old in zip(live,groups[False,'woven'],strict=True):
        assert (r['body'],r['seed'])==(old['body'],old['seed'])
        print(r['body'],r['seed'],old['moving'],r['moving'],r['hubLoss'],r['shamLoss'])


def meta():
    rows=records(ROOT/'meta-1601.jsonl')
    assert len(rows)==len({(r['seed'],r['body']) for r in rows})==6
    print('Regulatory peak depths', [r['metaDepth'] for r in rows])
    print('Cut, first eight, last eight, full pressure gap, response, change vs intact, deviation')
    for name in rows[0]['metrics']:
        cells=[r['metrics'][name] for r in rows]
        print(name,*[round(mean(col),8) for col in zip(*cells,strict=True)])
    for a,b in [('peak','matched'),('hub','sham'),('upOnly','intact'),('scramble','intact'),
                ('equal','intact'),('flat','intact'),('fundamental','intact')]:
        print(a,b,'number higher (late, overall, motor response, deviation)',
              *[sum(r['metrics'][a][j]>r['metrics'][b][j] for r in rows) for j in (1,2,3,5)])


def balance():
    rows=records(ROOT/'stability-ii.jsonl')
    assert len(rows)==len({(r['seed'],r['body'],r['mode']) for r in rows})==24
    for mode in ('plain','slope','reverse','local'):
        rs=[x for x in rows if x['mode']==mode]
        print(mode,'deviation, late deviation, moving with and without shove, contact frames after shove')
        print(*(round(mean(x[k] for x in rs),6) for k in
                ('deviation','late','pushedMoving','moving','pushedHits')))
        for k in ('velocityGap','passiveGap','motorGap'):
            print(k,*[round(mean(col),7) for col in zip(*(x[k] for x in rs),strict=True)])
        print('lower final than initial velocity gap',
              sum(x['velocityGap'][-1]<x['velocityGap'][0] for x in rs))


if __name__=='__main__':
    report()
    meta()
    balance()
