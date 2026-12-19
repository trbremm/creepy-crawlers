"""Read-only scoring of #822. Report code 2 is abstention."""
import json
from pathlib import Path


def summarize(path):
    head,*records,clock=map(json.loads,Path(path).read_text().splitlines())
    assert [r['seed'] for r in records]==[101,211,307]
    print('seconds',clock['seconds'])
    for case,h in head['histories'].items():
        prior=h['answers'][0][1]
        truth=h['truth'][0][1]
        print(case,'prior/target',prior,truth,'errors K,M by stream',
              [[[int(x!=y) for x,y in zip(a,b,strict=True)]
                for a,b in zip(s,t,strict=True)] for s,t in zip(h['answers'],h['truth'],strict=True)])
        for fee in (.05,.6):
            by_seed=[[x for x in r['records'][case] if x['fee']==fee] for r in records]
            rows=sum(by_seed,[])
            assert len(rows)==24
            print(fee,'looks',[sum(x['look'] for x in group) for group in by_seed],
                  'on agreement',sum(x['look'] and x['eye']==prior[0] for x in rows))
            for i,name in enumerate(('useful','sham','cut','never')):
                reports=[x['reports'][i] for x in rows]
                loss=sum(x['loss'][i] for x in rows)
                wrong=sum(v not in (2,truth[0]) for v in reports)
                abstain=reports.count(2)
                assert abs(loss-wrong-.4*abstain-(0 if i==3 else fee*sum(x['look'] for x in rows)))<1e-6
                fixes=sum(x['look'] and i!=3 and v==truth[0]!=prior[0]
                          for x,v in zip(rows,reports))
                print(name,'fix wrong abstain harm loss',fixes,wrong,abstain,
                      wrong if truth==prior else 0,round(loss,3))


if __name__=='__main__':
    summarize('log/2026-12-19/0831-cue.jsonl')
