"""Run from information with python -B reread140/audit.py."""
import sys,json,subprocess
from itertools import product
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from apprentice import simulate
bits=np.array(list(product([0,1],repeat=6)))
gs=[]
for a,b in product([0,1],repeat=2):
    gs.extend(simulate([[0,2*a],[1,2*b]],.2+.6*bits[:16,2:],'freeze'))
worlds=json.loads(subprocess.check_output(['node',str(D/'world.cjs')],input=json.dumps(gs),text=True))
m=np.array([w['m'] for w in worlds])
link=np.array([w['links'] for w in worlds])
diff=np.linalg.norm(m[:,None]-m[None,:],axis=-1)>1e-8
adj=(bits[:,None]!=bits[None,:]).sum(2)==1
for title,x in [('links',link[:,None]!=link[None,:]),('moves',diff.any(2))]:
    print(title,len(np.unique(x,axis=0)), 'separated by bit', [int(x[range(64),np.arange(64)^(32>>k)].sum()) for k in range(6)])
counts=diff.sum(2)
# For each one-flip error, eliminate candidates by the observation of a desired target.
report={}
for key,dist in [('moves',counts),('links',link[:,None]!=link[None,:]),('other',counts[:,np.arange(64)^32])]:
    records=[]
    for i,j in zip(*np.where(adj)):
        candidates=np.flatnonzero(adj[i] & (dist[:,j]==0))
        records.append([int(i),int(j),candidates.tolist()])
    print(key,sum(c==[j] for i,j,c in records),'/384')
    report[key]=records
report['oneCueClasses']=[len(np.unique(x,axis=0)) for x in diff.transpose(2,0,1)]
report['witness']=np.where(diff.any(2),diff.argmax(2),-1).tolist()
print('best single',max(report['oneCueClasses']),np.argmax(report['oneCueClasses']))
(D/'teacher.json').write_text(json.dumps(report))
(D/'worlds.json').write_text(json.dumps([dict(bits=b.tolist(),g=g,**w) for b,g,w in zip(bits,gs,worlds)]))
