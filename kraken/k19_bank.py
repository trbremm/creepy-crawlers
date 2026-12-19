"""Audit paired newborn Kraken results. No motor or live controller role."""
import json
from pathlib import Path
from math import isclose

ROOT = Path(__file__).parent / 'results' / 'k19'


def audit(row):
    saved = row['saved']
    purchases = sum(t[2] for t in row['trials'])
    updates = sum(t['age'] for c in saved['cells'] for t in c['trials'])
    assert len(row['trials'])==24 and saved['age']==12288
    assert len(saved['cells'])==4 and all(len(c['trials'])==4 for c in saved['cells'])
    # Staged slots wait 0,32,64,96 returns per cell. Every slot matured here.
    assert updates==row['updates']==4*purchases-(0 if row['bank'] else 4*(32+64+96))
    for k in ('intact','cut'):
        correct,opened,net,_ = row[k]['stats']
        assert isclose(net,correct-.075*opened)
        assert 8*sum(m.bit_count() for m in row[k]['masks'])==opened
    return purchases,updates


def metrics(row):
    purchases,updates = audit(row)
    hits,n,net,_ = row['intact']['stats']
    return [hits,n,net,row['cut']['stats'][2],purchases,updates,
            row['startBytes'],row['endBytes'],row['cpuMicros']/1e6]


def main():
    pairs = []
    for i,seed in enumerate((101,211,307)):
        data = json.loads((ROOT / f'bank{i}.json').read_bytes())
        assert len(data)==6
        for order in (2,3,4):
            a,b = sorted((r for r in data if r['order']==order),key=lambda r:r['bank'])
            assert not a['bank'] and b['bank']
            x,y = metrics(a),metrics(b)
            pairs.append((order,x,y))
            print(seed,order,*(round(z,3) for z in (x[2],y[2],y[2]-x[2])),
                  'orders',*[tuple(c['order'] for c in r['saved']['cells']) for r in (a,b)])
    print('world bank hits open net cutNet trainingOpen updates initialBytes finalBytes cpuSeconds')
    for world in (2,3,4,None):
        for slot in (1,2):
            rows = [r[slot] for r in pairs if world in (None,r[0])]
            print(world,slot==2,*(round(sum(c),4) for c in zip(*rows,strict=True)))


if __name__ == '__main__':
    main()
