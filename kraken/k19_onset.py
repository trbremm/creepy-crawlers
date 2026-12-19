"""Audit eligibility controls on the original and fine grids."""
import json
from .k19_bank import ROOT, audit

ARMS = ('staged','immediate','delayed')


def triplet(rows,order):
    group = [r for r in rows if r['order']==order]
    assert [r['name'] for r in group]==list(ARMS)
    assert len({r['startBytes'] for r in group})==1
    for r in group:
        assert r['bank']
        # The old auditor's bank flag denotes immediate updates.
        audit(dict(r,bank=r['name']!='staged'))
        assert r['fine']['stats'][1]==sum(m.bit_count() for m in r['fine']['masks'])
        for c in r['saved']['cells']:
            assert all(t%256==0 for t,_,_ in c['births'])
    return group


def main():
    bodies = [json.loads((ROOT / f'onset{i}.json').read_bytes()) for i in range(3)]
    for order in (2,3):
        groups = [triplet(rows,order) for rows in bodies]
        print('world seed arm net fine updates firstOrder@step')
        for seed,rows in zip((101,211,307),groups,strict=True):
            for r in rows:
                first = [f"{c['births'][0][1]}@{c['births'][0][0]}" if c['births']
                         else '-' for c in r['saved']['cells']]
                print(order,seed,r['name'],round(r['intact']['stats'][2],3),
                      round(r['fine']['stats'][2],3),r['updates'],*first)
        if order==2:
            for j in (0,1):
                for grid in ('net','fine'):
                    vals=[[round(r['earlier'][j][grid],3) for r in rows] for rows in groups]
                    print(groups[0][0]['earlier'][j]['age'],grid,vals,
                          [round(sum(col),3) for col in zip(*vals,strict=True)])
        for exam in ('intact','fine'):
            s,b,d = [sum(r[exam]['stats'][2] for r in col)
                     for col in zip(*groups,strict=True)]
            print(exam,'staged immediate delayed shift gap fraction',
                  *(round(x,4) for x in (s,b,d,d-b,s-b,(d-b)/(s-b))))


if __name__ == '__main__':
    main()
