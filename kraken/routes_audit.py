"""Offline physics and timing audit. No access to either motor port."""
from pathlib import Path
import numpy as np
import json,sys

folder=Path(sys.argv[1])
load=lambda name:json.loads((folder/(name+'.json')).read_bytes())

def zeta(p,q):
    # As in volumes/chorus_loops.py, this measures the return operator.
    block=np.zeros((p+q,p+q))
    block[:p,:p]=np.roll(np.eye(p),1,axis=0)
    block[p:,p:]=np.roll(np.eye(q),1,axis=0)
    det=np.polynomial.polynomial.polymul([1]+[0]*(p-1)+[-1],[1]+[0]*(q-1)+[-1])
    traces=[]
    for n in range(1,2*p*q+1):
        traces.append(int(np.trace(np.linalg.matrix_power(block,n))))
        assert traces[-1]==(p if n%p==0 else 0)+(q if n%q==0 else 0)
    for z in (.1,.45,.75,.9):
        np.testing.assert_allclose(np.linalg.det(np.eye(p+q)-z*block), (1-z**p)*(1-z**q))
        flipped=block.copy()
        flipped[:p,:p]=flipped[:p,:p].T
        np.testing.assert_allclose(np.linalg.det(np.eye(p+q)-z*flipped),(1-z**p)*(1-z**q))
    return dict(inverseZeta=det.tolist(),traces=traces,firstJoint=int(np.lcm(p,q)))

def count(rows):
    return dict(n=len(rows),first=sum(r['first']==r['target'] for r in rows),
                held=sum(r['first']==r['target'] and r['held']>=25 for r in rows),
                instant=sum(r['at']==0 for r in rows),miss=sum(r['at']==-1 for r in rows),
                route=sum((r['flow'][6]-r['flow'][1])*r['target']>1e-8 for r in rows))

out={key:count(load(key)) for key in ['pilot','joint','linear']}
for key in ['panel','clock','stack','school','late','fresh','valve','majority','lastBlock','jitter','stress','beat','wider']:
    data=[load(key+str(i)) for i in range(3)]
    rows=sum([d['rows'] if isinstance(d,dict) else d for d in data],[])
    for name in sorted(set(r.get('name',key) for r in rows)):
        tests=[r for r in rows if r.get('name',key)==name]
        summary=count(tests)
        if key in ['late','fresh','valve']:
            pairs=list(zip(tests[::2],tests[1::2]))
            for a,b in pairs:
                assert a['target']==-b['target']
                assert np.sum(np.cumsum(a['pattern'])!=np.cumsum(b['pattern']))==1
                if key!='late':assert a['before']==b['before']
            summary['pairs']=sum(a['first']==a['target'] and b['first']==b['target'] for a,b in pairs)
        if key in ['majority','lastBlock']:
            switches=[]
            for j in range(3):
                matches=0
                for d in data:
                    for side in (-1,1):
                        table={r['bits']:r for r in d if r['world']==side}
                        for b in range(8):
                            if b & (1<<j):continue
                            x,y=table[b],table[b^(1<<j)]
                            assert x['before']==y['before']
                            if x['target']!=y['target'] and x['first']*y['first']==-1:matches+=1
                switches.append(matches)
            summary['switchesOf12']=switches
        if key in ('jitter','stress','wider'):
            for pivotal in [False,True]:
                group=[r for i,d in enumerate(data) for r in d if
                    (sum((r['bits']>>j)&1 for j in range(3) if j!=i)==1)==pivotal]
                summary['pivotal' if pivotal else 'other']=count(group)
        out[name]=summary
for name,row in out.items():print(name,*row.values())
matched=[(a,b) for i in range(3) for a,b in zip(load('fresh'+str(i)),load('valve'+str(i)),strict=True)]
assert all(x['before']==y['before'] and x['flow']==y['flow'] for x,y in matched)
out['outletReversals']=sum(x['first']*y['first']==-1 for x,y in matched)
out['rings']=[zeta(5,7),zeta(10,14)]
# Harmonics of the joint period: score the smallest signed separation
# across training gaps and neighbouring samples. No motor outcomes enter.
gaps=np.array([6,11,13,18])
signs=np.array([1,-1,-1,1])
margins=[]
for h in range(1,18):
    diff=gaps[:,None,None]+np.array([-1,0,1])[None,:,None]-gaps[None,None,:]
    match=np.cos(2*np.pi*h*diff/35)@signs
    margins.append(float((signs[:,None]*match).min()))
assert np.argmax(margins)+1==3
out['margins']=margins
(folder/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
