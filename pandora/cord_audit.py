"""Read local Compass Cord traces. Only print aggregates after validating replay."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
from .cord import study, ROOT


def winner(v):
    a,b=v['private']
    return 'agree' if a==b else 'A' if v['joint']==a else 'B' if v['joint']==b else 'other'


def summarize(rows):
    votes=[r['actual'] for r in rows]
    print('Recorded',len(rows),Counter(map(winner,votes)))
    print('Conflict pairs',Counter(tuple(v['private']) for v in votes if winner(v)!='agree'))
    print('Bearing gain',Counter('A' if a>b else 'B' if b>a else 'tie'
          for v in votes if 'angles' in v for a,b in [v['gain']]))
    for k in sorted({int(r['t']//300) for r in rows}):
        print('Minutes',k*5,'to',k*5+5,Counter(winner(r['actual']) for r in rows if int(r['t']//300)==k))
    for i,name in enumerate(('silent','split','still')):
        alt=[r['probes'][i] for r in rows]
        same=[(winner(v),winner(u)) for v,u in zip(votes,alt)
              if v['private']==u['private'] and winner(v)!='agree']
        print(name,Counter(map(winner,alt)),'joint changes',
              sum(v['joint']!=u['joint'] for v,u in zip(votes,alt)),
              'same dispute (recorded, probe)',Counter(same))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    config=json.dumps(study()).encode()
    for path in parser.parse_args().paths:
        result=subprocess.check_output(['node','pandora/cord_audit.mjs',str(path.resolve())],
                                       cwd=ROOT,input=config)
        rows=[json.loads(line) for line in result.splitlines()]
        print('Matched commands',rows.pop()['count'])
        summarize(rows)
