"""Compare votes without letting more active worlds dominate the imbalance."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean


def report():
    arms=defaultdict(dict)
    for suffix in ('','-controls','-material','-asymmetry','-lag'):
        path=Path(__file__).with_name('results')/('cord'+suffix+'.jsonl')
        for line in path.read_text().splitlines():
            row=json.loads(line)
            if 'sweep' in row:
                continue
            k=row['body'],row['seed']
            arm=arms[row['arm'].removeprefix('rebid+')]
            assert k not in arm
            arm[k]=row
    expected={(b,s) for b in ('yin','yang') for s in (71,83,97)}
    for name,rows in arms.items():
        assert set(rows)==expected
        wins=[r['conflictWins'] for r in rows.values()]
        gaps=[abs(a-b)/(a+b) for a,b in wins if a+b]
        print(name,[sum(x) for x in zip(*wins)],'imbalance',round(mean(gaps),3),
              'worlds with disputes',len(gaps),'rolls',sum(r['rolls'] for r in rows.values()))
    for src,dst in [('live','swap'),('offset','offset+reverse+swap')]:
        for key in expected:
            a,b=arms[src][key],arms[dst][key]
            assert a['conflictWins']==b['conflictWins'][::-1]
            assert a['travel']==b['travel']
            assert [(r['frame'],r['heading']) for r in a['actions']]==[
                (r['frame'],r['heading']) for r in b['actions']]


if __name__=='__main__':
    report()
