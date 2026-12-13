"""Evolve two local clocks by reconstruction only. No teaching signal at runtime."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[key]='1'
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'locking'))
from lock import basis, stimulus, T, N, BINS, V, SCALE, tree, project, pulses, counter_values
from adaptive import adapt

def source(seed,kind,index,length=N,prefix=40):
    rng=np.random.default_rng(seed)
    w=rng.uniform(-1,1,(length,2))
    if kind!='independent':
        if kind=='smooth':
            for j in range(1,prefix):
                w[j,0]=.9*w[j-1,0]+.1*w[j,0]
            w[:prefix,0]/=max(abs(w[:prefix,0]))
        w[:prefix,1]=w[:prefix,0]
    return w,stimulus('joint',index%3)[:length]

def features(raw):
    # Causal trace. Time axis is the penultimate dimension.
    change=np.abs(np.diff(raw,axis=-2,prepend=raw[...,:1,:]))
    hist=np.zeros_like(change)
    for j in range(1,raw.shape[-2]):
        hist[...,j,:]=.875*hist[...,j-1,:]+change[...,j,:]
    return change,hist

def sigmoid(x):
    return 1/(1+np.exp(-np.clip(x,-30,30)))

def ticks(theta,signals):
    # Last two axes of theta are channel and four local weights.
    start,bias,onset,memory=np.moveaxis(theta,-1,0)
    d,h=signals
    rate=sigmoid(bias+d*onset+h*memory)
    phase=np.cumsum(rate,axis=-2)+sigmoid(start)
    events=np.diff(np.floor(phase),axis=-2,prepend=0)>0
    events[...,0,:]=True
    return events

def hold(raw,events):
    idx=np.arange(raw.shape[-2])[:,None]
    sampled=np.maximum.accumulate(events*idx,axis=-2)
    return np.take_along_axis(np.broadcast_to(raw,events.shape),sampled,axis=-2)

def circuit(raw,events,p):
    # Unbatched shelf path, used for all final scores.
    held=hold(raw,events).reshape(-1,T,2)
    y=tree(np.einsum('ntk,nktx->ntx',held,basis(p)),True)
    return project(y,adapt(y))

def batch_reconstruct(held,b):
    # Algebraic batch version of the two nonlinear stages and previous phase tracker.
    size,length=held.shape[:2]
    x=np.tanh(held[...,0,None]*b[None,:,:,0]+held[...,1,None]*b[None,:,:,1])
    y=np.tanh((np.roll(x,2,-1)+2*x+np.roll(x,-2,-1))[...,::2]/4)
    z=np.einsum('sntx,t->snx',y,np.exp(1j*V[:,0]))/(T*12)
    hx=z@np.cos(BINS)
    hy=z@np.sin(BINS)
    state=np.zeros((3,size))
    vel=np.zeros_like(state)
    out=np.empty((size,length,2))
    for i in range(length):
        u,a,c=state
        co,si=np.cos(u),np.sin(u)
        ca=co*hx[:,i]+si*hy[:,i]
        cb=co*hy[:,i]-si*hx[:,i]
        aa,bb=np.exp(-1j*a),1j*np.exp(-1j*c)
        qa,qb=ca*aa,cb*bb
        out[:,i,0]=qa.real/SCALE[0]
        out[:,i,1]=-qb.real/SCALE[1]
        # Solve the two by two normal equations for each candidate.
        l,m=(cb*aa).imag,(-ca*bb).imag
        r,s=-qa.real,-qb.real
        A,B,D=l*l+r*r+.0003,l*m,m*m+s*s+.0003
        det=A*D-B*B
        e=(D*qa.imag-B*qb.imag)/det
        f=(A*qb.imag-B*qa.imag)/det
        delta=-np.stack([l*e+m*f,r*e,s*f])
        vel=.98*vel+.16*delta
        state=state+.82*delta+vel
    return out

def irregular(w,seed,prefix):
    pos=np.arange(len(w))*T
    pos[1:]+=np.random.default_rng(seed).integers(0,4,len(w)-1)
    pos[prefix]=prefix*T
    return w[np.searchsorted(pos,np.arange(len(w)*T),side='right')-1]

def train(seed,jitter=False):
    rng=np.random.default_rng(9100+seed)
    # Three fixed drift schedules. Change training examples at each generation.
    length=80
    layouts=[basis(stimulus('joint',k)[:length]).transpose(0,2,1,3) for k in range(3)]
    def loss(pop,batch):
        total=0.
        for j,(w,p,raw) in enumerate(batch):
            ev=ticks(pop[:,None,:,:],features(raw))
            held=hold(raw,ev).reshape(len(pop),length,T,2)
            y=batch_reconstruct(held,layouts[j%3])
            if j==0:
                np.testing.assert_allclose(y[0],circuit(raw,ev[0],p).mean(-1),atol=1e-7)
            total+=np.mean((y-w)**2,axis=(1,2))
        return total/len(batch)
    center=np.tile([0.,-1.4,0.,0.],(2,1))
    spread=np.tile([1.6,1.7,3.,3.],(2,1))
    initial=center+spread*rng.normal(size=center.shape)
    elite=initial[None]
    log=[]
    for generation in range(20):
        pop=np.concatenate([elite,center+spread*rng.normal(size=(20-len(elite),2,4))])
        batch=[]
        for kind in ('random','smooth','independent'):
            for j in range(3):
                key=int(rng.integers(10**8,10**9))
                prefix=int(rng.integers(25,45))
                w,p=source(key,kind,j,length,prefix)
                if jitter and (generation+len(batch))%2:
                    raw=irregular(w,key+5000,prefix)
                    w=raw.reshape(length,T,2).mean(1)
                else:
                    raw=np.repeat(w,T,axis=0)
                batch.append((w,p,raw))
        score=loss(pop,batch)
        elite=pop[np.argsort(score)[:5]]
        center=elite.mean(0)
        spread=np.maximum(.12,.7*elite.std(0)+.3*spread)
        log.append([float(score.min()),float(np.median(score))])
    return dict(seed=seed,initial=initial.tolist(),theta=elite[0].tolist(),loss=log)

if __name__=='__main__':
    for seed in (1,2,3):
        jitter='jitter' in sys.argv
        model=train(seed,jitter)
        name='mixed' if jitter else 'clock'
        Path(f'{name}{seed}.json').write_text(json.dumps(model,indent=2))
        print(seed,model['theta'],model['loss'][-1],flush=True)
