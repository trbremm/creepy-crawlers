from pathlib import Path
import sys,json,itertools
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from volumes.memory_classes import refine,distinguish
worlds=json.loads((D/'worlds.json').read_text())
m=np.array([w['m'] for w in worlds])
d=np.linalg.norm(m[:,None]-m[None,:],axis=-1)>1e-8
# Verify each tolerance relation actually is an equivalence on this bank.
for a in (~d).transpose(2,0,1):
    assert not ((a@a)&~a).any()
sig=[tuple(row.tobytes() for row in x.T) for x in d]
def graph(states,ops):
    return {i:{**{('flip',k):(None,i^k) for k in ops},
               **{('read',q):(s,i) for q,s in enumerate(sig[i])}} for i in states}
states=range(64)
ops=[32,16,8,4,2,1]
counts={}
for n in range(7):
    for sub in itertools.combinations(ops,n):
        classes=refine(graph(states,sub))
        counts[str(sub)]=len(set(classes.values()))
print(counts)
tied=[i for i in states if i&14 in (0,14)]
print('tied', [len(set(refine(graph(tied,s)).values())) for s in [[],[32,16,14,1]]])
edges=graph(states,ops)
pairs=[]
for i,j in itertools.combinations(states,2):
    if not d[i,j].any():
        path=distinguish(edges,i,j)
        pairs.append([i,j,path])
print(len(pairs),pairs[:4])
(D/'future.json').write_text(json.dumps(dict(counts=counts,pairs=pairs),indent=1))
