"""Audit the exact archived writer at its six-bit boundary."""
import json,re
from pathlib import Path
from itertools import combinations
D=Path(__file__).resolve().parent
js=(D.parents[2]/'docs/volume/reread-engine.js').read_text(encoding='utf8')
s=json.loads(re.search('const shelf=(.*);',js).group(1))
reads=json.loads((D.parent/'glue134/reads.json').read_text())
out={}
for r in reads:
    if r['method']!='ridge' or r['split']!='fresh':continue
    a,b=r['text']
    score=[x+y+z for x,y,z in zip(s['bias'],s['rows'][a][0],s['rows'][b][1])]
    actual=[int(t>0) for t in score]
    assert [0,1,2*actual[0],2*actual[1],*actual[2:]]==r['actual']
    out[r['id']]=dict(text=r['text'],target=r['bits'],score=score,actual=actual)
for i,j in combinations(out,2):
    a,b=out[i],out[j]
    if a['text'][1]==b['text'][1] and a['actual']==b['actual'] and a['target']!=b['target']:
        print(i,j,a['text'],b['text'],a['actual'],a['score'][:2],b['score'][:2])
(D/'original.json').write_text(json.dumps(out,indent=1))
