import json, numpy as np
from pathlib import Path
out=Path(__file__).parent
records={}
for file in ['probe','reserve']:
    for k,row in json.loads((out/(file+'.json')).read_text()).items():
        if not k.startswith('plain-') or (file=='reserve' and not k.startswith('plain-2-')): continue
        s=np.array(row['scores'])
        y=np.array(row['target'])
        indices=np.argsort(y@[2,1])
        lo,a,b,hi=indices
        def relative(z):
            span=z[hi]-z[lo]
            return np.divide(z-z[lo],span,out=np.full_like(z,.5),where=abs(span)>1e-10)
        def constrained(z):
            v=relative(z)
            first=v[:,0]>v[:,1]
            return np.stack([first,~first],1)
        records[k]={}
        for name,value in [('raw',s>0),('mid',s>(s[lo]+s[hi])/2),
                           ('relative',constrained(s)),('hard',constrained((s>0).astype(float)))]:
            p=value[[a,b]].astype(int)
            # Replace just one requested bit from either known anchor.
            hit=(p==y[[a,b]])
            records[k][name]=dict(pred=p.tolist(),exact=int(hit.all(1).sum()),
                collateral=int((~hit).sum()),directed=int((p[1,0]>p[0,0])+(int(p[0,1]>p[1,1]))))
        print(k,[(name,d['exact'],d['collateral'],d['directed']) for name,d in records[k].items()])
(out/'anchors.json').write_text(json.dumps(records,indent=2))
