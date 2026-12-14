"""An external examiner may ask a reference body for observations."""
from pathlib import Path
import json,itertools
import numpy as np
D=Path(__file__).resolve().parent
teams=json.loads((D/'protocol.json').read_text())
w=json.loads((D/'worlds.json').read_text())[:16]
m=np.array([v['m'] for v in w])
# Equality signatures, verified in future.py
d=np.linalg.norm(m[:,None]-m[None,:],axis=-1)>1e-8
obs={'links':[v['links'] for v in w]}
for flip in [0,1,2,4,8]:
    for q in range(81):
        obs[f'{flip}/{q}']=[d[i^flip,:,q].tobytes() for i in range(16)]
def groups(rows,vals):
    buckets={}
    for i in rows:buckets.setdefault(vals[i],[]).append(i)
    return list(buckets.values())
def lost(gs):return sum(len(g)*(len(g)-1)//2 for g in gs)
def tree(g,menu,depth):
    if len(g)<2 or not depth:return dict(inputs=g)
    q=min(menu,key=lambda k:lost(groups(g,obs[k])))
    gs=groups(g,obs[q])
    if len(gs)==1:return dict(inputs=g)
    return dict(inputs=g,ask=q,children=[tree(h,menu,depth-1) for h in gs])
def leaves(t,n=0):
    if 'ask' not in t:yield t['inputs'],n
    for child in t.get('children',[]):yield from leaves(child,n+1)
keys=list(obs)
result={}
for key,r in teams.items():
    if not key.startswith(('now','future')):continue
    result[key]={}
    for name,menu,depth in [('none',[],0),('links',keys[:1],1),('current',keys[1:82],1),
                             ('flip',keys[82:],1),('adaptive',keys[1:],16)]:
        ts=[tree(g,menu,depth) for g in groups(range(16),r['sent'])]
        ls=[p for t in ts for p in leaves(t)]
        stats=[sum(len(g)==1 for g,n in ls),lost([g for g,n in ls]),max(n for g,n in ls),sum(n*len(g) for g,n in ls)]
        result[key][name]=dict(trees=ts,unique_pairs_depth_calls=stats)
        print(key,name,stats)
        if key=='now11': print(next(t for t in ts if 4 in t['inputs']))
(D/'questions.json').write_text(json.dumps(result,indent=1))
