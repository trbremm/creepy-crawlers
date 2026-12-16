"""Frozen phrase probes. From information/ use ../dish/.venv/Scripts/python -B reread.py."""
import json, sys
from itertools import product
import numpy as np
from glue import HOME, BEHAVIOR, BODY, POLICY, GROWTH, NEW, SHAPE
from portrait import scribe

OUT = HOME/'reread140'
Y = [POLICY, [(g[0],g[-1]) for g in GROWTH]]
Q = ['Genome','Avoid food?','Avoid predators?','Wide spacing?','Strong firing?',None]
FAMILIES = [
    ('approaches','avoids','Closely spaced','Far apart','weak','powerful'),
    ('moves toward','moves away from','Crowded','Scattered','low','high'),
    ('heads for','retreats from','Tightly clustered','Widely separated','soft','forceful')]
def family(i):
    toward,away,near,far,weak,strong=FAMILIES[i]
    def phrase(p,reverse):
        parts=[v+' '+n for v,n in zip([[toward,away][k] for k in p],['food','predators'])]
        return 'It '+' and '.join(parts[::-1] if reverse else parts)
    return [[phrase(p,r) for p in POLICY] for r in range(2)]+[
        [f"{[near,far][s]} nerves with {[weak,strong][g]} impulses" for s,g in Y[1]]]

school=[[t for group in role for t in group] for role in [BEHAVIOR,BODY]]
def prompt(t,q):
    return scribe.prompt([t]).rsplit('Genome:',1)[0]+q+':' if q else 'Crawler instructions: '+t

def collect(texts):
    prompts=[prompt(t,q) for t in ['Wait']+texts for q in Q]
    a,device=scribe.encode(prompts)
    a=a.astype(float).reshape(-1,len(Q),a.shape[-1])
    z=a[1:]-a[:1]
    return z/np.maximum(np.linalg.norm(z,axis=-1,keepdims=True),1e-12)

def fit(x,y):
    m=x.mean(0)
    a=x-m
    w=a.T@np.linalg.solve(a@a.T+.001*np.eye(len(a)),y-y.mean(0))
    return np.vstack([w,y.mean(0)-m@w])

def scores(x,w):
    return np.einsum('tqd,rqdk->trqk',np.concatenate([x,np.ones((*x.shape[:2],1))],2),w)

def read(z,r,method):
    qs={'plain':[0,0],'ask':[1+2*r,2+2*r],'swap':[2+2*r,1+2*r],'end':[5,5]}[method]
    return z[:,r,qs,[0,1]]

def run(mode):
    groups={'original':[NEW,SHAPE]}
    for i in range(3 if mode=='reserve' else 2):
        groups[str(i)]=family(i)
    texts=sum(school,[])+[t for gs in groups.values() for g in gs for t in g]
    path=OUT/(mode+'.npz')
    if not path.exists():
        x=collect(texts)
        w=np.stack([[fit(x[r*12:r*12+12,q],np.repeat(Y[r],3,0)*2-1)
                     for q in range(len(Q))] for r in range(2)])
        np.savez_compressed(path,x=x,w=w,texts=texts)
    data=np.load(path)
    assert data['texts'].tolist()==texts
    z=scores(data['x'],data['w'])
    out={}
    for method in ['plain','ask','swap','end']:
        for name,gs in groups.items():
            for j,g in enumerate(gs):
                r=int(j==len(gs)-1)
                a=read(z[[texts.index(t) for t in g]],r,method)
                y=np.array(Y[r])
                pairs=[[(l,h) for l,h in product(range(4),repeat=2)
                        if y[h,k]-y[l,k]==1 and y[h,1-k]==y[l,1-k]] for k in range(2)]
                rank=[[float(a[h,k]-a[l,k]) for l,h in ps] for k,ps in enumerate(pairs)]
                key=f'{method}-{name}-{j}'
                out[key]=dict(text=g,scores=a.tolist(),target=y.tolist(),delta=rank)
                print(key,int(((a>0)==y).all(1).sum()),'rank',int((np.array(rank)>0).sum()),np.round(a.T.flatten(),3))
    (OUT/(mode+'.json')).write_text(json.dumps(out,indent=1))

if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else 'probe')
