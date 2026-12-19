"""Audit the archived comparisons. python -B -m argiope.inward_scores"""
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]/'results/2026-12-19'


def records(name):
    return [json.loads(x) for x in (ROOT/f'1249-{name}.jsonl').read_text().splitlines()]


def audit():
    rows=sum([records(k) for k in (71,97,127)],[])
    for mode in ('quill','edge','center','cut'):
        group=[r for r in rows if r['mode']==mode]
        assert [r['seed'] for r in group]==[71,83,97,109,127,139]
        print(mode, 'meals deaths rapid switches',
              sum(r['meals'] for r in group),sum(sum(r['deaths'].values()) for r in group),
              sum(r['rapid'] for r in group),sum(r['switches'] for r in group))
    for k in ('swim','swim36'):
        rows=records(k)
        assert len(rows)==24
        print(k)
        parent=[r['result'] for r in rows if r['mode']=='parent']
        for mode in ('parent','edge','center','cut'):
            group=[r for r in rows if r['mode']==mode]
            assert [r['angle'] for r in group]==[0,.37,-.61,.19,-.48,.82]
            joins=[]
            for r in group:
                arms={name for _,name,_ in r['births']}
                joins.append(sum({1,2,4,5}.issubset({site for _,arm,site in r['births'] if arm==name})
                                 for name in arms))
            scores=[r['result'] for r in group]
            if mode=='cut':
                assert scores==parent
            print(mode,joins,{key:round(mean(r[key] for r in scores),6) for key in parent[0]},
                  'late wins',sum(a['late']>b['late'] for a,b in zip(scores,parent)))


if __name__=='__main__':
    audit()
