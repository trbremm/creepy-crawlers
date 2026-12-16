"""Offline multi-scale probe. No motor controller or labels in the material."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
import json
from pathlib import Path
import numpy as np
from numpy.linalg import norm
from .shadow import dna, save, digest


def stream(seed,width,independent=False):
    x=seed*1693
    def draw():
        nonlocal x
        x=(1664525*x+1013904223)%2**32
        return x/2**32
    lights=[]; ends=[]; labels=[]
    for k in range(48):
        if k%2==0 or independent:
            first=int(draw()<.5)
        label=first if independent or k%2==0 else 1-first
        base=24+6*draw() if k>=24 else 20
        gap=13+int(8*draw())
        for t in range(-gap-width-label,1):
            lights.append((3*base if t>=-width-label and t<0 else base)+(draw()-.5)*(3 if k>=24 else 1))
        ends.append(len(lights)-1)
        labels.append(label)
    return lights+[lights[-1]]*3,ends,labels


def score(features,y):
    # Evaluate each life independently, using only training labels for the reader.
    flat=features.reshape(len(y),48,-1)
    centres=np.stack([np.stack([f[:24][l[:24]==j].mean(0) for j in (0,1)]) for f,l in zip(flat,y)])
    d=((flat[:,:,None,:]-centres[:,None,:,:])**2).sum(-1)
    return ((d[:,24:].argmin(2)==y[:,24:]).sum(1)).tolist()


def read(states,y,V):
    # Spatial modes come from contact geometry, in increasing order of stiffness.
    modes=states@V
    single=states[:,:,0,:]
    def separation(x):
        return np.stack([f[l[:24]==1].mean(0)-f[l[:24]==0].mean(0) for f,l in zip(x[:,:24],y)])
    delta=separation(single)
    best=np.argmax(np.abs(delta),1)
    one=single[np.arange(len(y)),:,best]
    strongest=np.argmax(np.abs(separation(modes[:,:,0])),1)
    return {k:score(f,y) for k,f in {
        'one_bond':one,'mean':single.mean(2),'all':single,'four':states,
        'mode':modes[np.arange(len(y)),:,:,strongest],
        'smooth':modes[:,:,:,:8],'middle':modes[:,:,:,8:40],'fine':modes[:,:,:,40:],
        'ordered_differences':np.diff(states,axis=2)}.items()}


def run(folder,independent):
    data=json.loads((folder/"evidence.json").read_bytes())
    b=dna.grow(dna.write())
    if digest(b)!=data['anatomy']:raise ValueError('Different anatomy')
    n=len(b['bonds']); g=np.array(b['geometry']['xyz'])
    B=np.zeros((len(g),n)); axis=np.zeros(n)
    for k,(i,j,l) in enumerate(b['bonds']):
        B[[i,j],k]=1
        axis[k]=(g[j,0]-g[i,0])/l
    B=B[B.any(axis=1)]
    L=np.eye(n)-.5*B.T@(B/B.sum(1,keepdims=True))
    eig,V=np.linalg.eigh(L)
    mix=np.eye(n)-(1-np.exp(-.3))*L
    cases=[(r,k) for r in data['rows'] if r['gain'] in (1.28,1.5) for k in (5,9,14)]
    seq=[stream(r['seed']+(9000 if independent else 6000),k,independent) for r,k in cases]
    y=np.array([v[2] for v in seq])
    T=max(len(v[0]) for v in seq)
    lights=np.array([v[0]+[v[0][-1]]*(T-len(v[0])) for v in seq]).T
    ends=np.array([v[1] for v in seq])
    D=np.array([r['gain']/(1+5*np.square(r['z'])) for r,_ in cases])
    x=np.zeros_like(D); res=np.ones_like(x)
    native=x.copy(); u=x.copy(); v=x.copy(); solo=x.copy(); w=x.copy()
    # Restoring tension plus nearest-neighbour exchange. Same damping and
    # matched average diagonal stiffness for the independent oscillator control.
    K=.08*np.eye(n)+.85*L
    solo_k=np.trace(K)/n
    memory={name:np.zeros((len(cases),48,4,n)) for name in ('bent','native','wave','isolated')}
    for t,light in enumerate(lights):
        prev=lights[max(0,t-1)]
        force=.12*np.clip(np.tanh(4*(light-prev)/prev)[:,None]*axis-.12,0,1)
        x=.15*np.tanh(((x*D*res)@mix+force)/.15)
        res+=.08*(1-res)-.025*res*(x/.15)**2
        native=np.exp(-.1/.42)*(native@mix)+force
        v=.80*v-u@K+force
        u+=v
        w=.80*w-solo_k*solo+force
        solo+=w
        a,j=np.where((ends<=t)&(t<ends+4))
        for name,f in zip(memory,(x,native,u,solo)):
            memory[name][a,j,t-ends[a,j]]=f[a]
    result={name:read(f,y,V) for name,f in memory.items()}
    if not independent:
        control=json.loads((folder/'challenge.json').read_bytes())
        np.testing.assert_array_equal(result['bent']['all'],[r['local'] for r in control])
    # Unforced ring-down from a single positive point impulse.
    z=np.zeros(n); z[32]=1
    trace=[]; v=z.copy();u=z.copy();diff=z.copy()
    for _ in range(100):
        trace.append([float(diff[32]),float(u[32]),float(norm(u))])
        diff=np.exp(-.1/.42)*(mix@diff)
        v=.80*v-K@u
        u+=v
    out=dict(independent=independent,cases=[(r['seed'],k,r['gain']) for r,k in cases],
             readouts=result,ringdown=trace,frequencies=(np.arccos((1.8-(.08+.85*eig))/(2*np.sqrt(.8)))/(2*np.pi*.1)).tolist())
    save(folder/('waves-fresh.json' if independent else 'waves.json'),out)
    print('independent',independent,'ringdown',np.sign(np.array(trace)[:50,1]).tolist().count(-1))
    for name,r in result.items():
        print(name,{k:sum(v[:48]) for k,v in r.items()})


if __name__=='__main__':
    import sys
    for new in (False,True):run(Path(sys.argv[1]),new)
