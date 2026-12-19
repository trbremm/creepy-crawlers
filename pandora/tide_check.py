"""Audit aggregate synthetic Tide records without starting a body."""
import json
from pathlib import Path


def load(name,seeds):
    path=Path(__file__).with_name('results')/(name+'.jsonl')
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows)==6
    assert {(r['body'],r['seed']) for r in rows}=={
        (body,seed) for body in ('yin','yang') for seed in seeds}
    return rows


def report(name,seeds,parts):
    rows=load(name,seeds)
    for body in ('yin','yang'):
        for part in parts:
            scores=[row[part] for row in rows if row['body']==body]
            base=sum(s['oracle'] for s in scores)
            gains=[round(100*(1-sum(s['errors'][j] for s in scores)/base),2)
                   for j in range(3)]
            wins=sum(s['errors'][0]<s['oracle'] for s in scores)
            print(name,body,part,gains,wins)
            if name=='tide':
                assert wins==3 and gains[2]<0


if __name__=='__main__':
    report('return-probe',(101,173,239),('known','new'))
    report('tide',(331,419,557),('known','new'))
    for tag,seeds in [('pair',(641,673,709)),('balanced',(811,829,857)),
                      ('relative',(911,941,971)),('control',(911,941,971)),
                      ('continuous',(1103,1123,1151)),('reset',(1103,1123,1151))]:
        report('tide-'+tag,seeds,('first','second','third','pooled'))
    for a,b,seeds in [('relative','control',(911,941,971)),
                      ('continuous','reset',(1103,1123,1151))]:
        for x,y in zip(load('tide-'+a,seeds),load('tide-'+b,seeds),strict=True):
            assert (x['seed'],x['body'],x['pairs'])==(y['seed'],y['body'],80)
            for k in ('first','second','third','pooled'):
                assert x[k]['oracle']==y[k]['oracle']
                assert x[k]['errors'][2]==y[k]['errors'][2]
    for row in load('tide-life',(331,419,557)):
        assert row['restart'] and row['lessons']>0
        print(row)
