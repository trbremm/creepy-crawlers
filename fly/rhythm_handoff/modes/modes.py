"""Two wants, four phase choices, one shared Pascal tree and shelf counters."""
import os, sys, json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'decide'))
os.environ.update(ILEVEL='probe', JIT1='0', SIGMA='0.05', THREADS='1')
from integrator import Counter

T=8
LANES=24
N=256
ARMS={'same':(0,0),'space':(1,0),'time':(0,1),'both':(1,1),'separate':(0,0)}
def carriers(space,time):
    x=np.arange(24)*np.pi/12
    t=np.arange(T)*np.pi/4
    return np.stack([np.cos(x)*np.cos(t[:,None]),
                     np.cos(x-space*np.pi/2)*np.cos(t[:,None]-time*np.pi/2)])

def tree(frames,nonlinear):
    # Streaming two-stage fan. Each call takes a continuous sequence of frames.
    x=frames.reshape(-1,24)
    def step(a,side):
        out=np.zeros_like(a)
        out[1:]=np.roll(a[:-1],side,axis=1)
        return out
    act=np.tanh if nonlinear else lambda a:a
    root=np.pad(x,((0,2),(0,0)))
    left,right=[act(step(root,s)) for s in (-1,1)]
    ll=step(left,-1)
    mid=(step(left,1)+step(right,-1))/2
    rr=step(right,1)
    # Read the actual 12 columns after both transport ticks.
    return act((ll+2*mid+rr)/4)[2:,::2].reshape(-1,T,12)

def signals(wants,arm,nl,propagate=tree):
    c=carriers(*ARMS[arm])
    # Calibrate one unit tone independently of the test sequence.
    decoder=c[:,:,::2]
    scale=np.mean(propagate(c,nl)*decoder,axis=(1,2))
    def read(r):
        return np.einsum('ntx,ktx->nkt',r,decoder)/12/scale[None,:,None]
    waves=wants[:,:,:,None]*c
    a=read(propagate(waves[:,0],nl))[:,0]
    b=read(propagate(waves[:,1],nl))[:,1]
    solo=np.stack([a,b],axis=1)
    mixed=solo if arm=='separate' else read(propagate(waves.sum(1),nl))
    return np.stack([mixed,solo])

def score(pred,y):
    pair,solo=pred
    rms=lambda v:np.sqrt(np.mean(v**2,axis=0)).tolist()
    hits=(pair[:,0]-pair[:,1])*np.sign(y[:,0]-y[:,1])
    return dict(error=rms(pair-y),leak=rms(pair-solo),
        choice=float(np.mean((hits>0)+.5*(hits==0))))

def pulses(x):
    # Stateless, symmetric comparator bank. No cumulative rounding or carry.
    thresholds=(np.arange(LANES)+.5)*4/LANES
    return (np.sign(x)[...,None,:]*(np.abs(x)[...,None,:]>thresholds[:,None])).astype(np.int8)

def counter_values(events,density,seed):
    # Identical event strings start in the same state and have identical outputs.
    c=Counter(len(events),m=density,seed=620+seed,part=f'twoway_s{seed}',ns=16,start=.5)
    zero=c.level().copy()
    for event in events.T:
        c.tick(event>0,event!=0)
    return (c.level()-zero)*16

def main():
    rng=np.random.default_rng(2026121237)
    u=rng.uniform(-1,1,(N,2))
    v=rng.uniform(-1,1,(N,2))
    frames=np.repeat(u[:,:,None],T,axis=2)
    # Change only B at the midpoint. Compare A against its own isolated response.
    switched=frames.copy()
    switched[:,1,T//2:]=v[:,1,None]
    samples=[]
    labels=[]
    for nl in (False,True):
        for arm in ARMS:
            for change,x in enumerate([frames,switched]):
                samples.append(signals(x,arm,nl))
                labels.append((nl,arm,change,x.mean(2)))
    x=np.stack(samples)
    assert np.max(abs(x))<4, np.max(abs(x))
    ev=pulses(x)
    keys=(ev.astype(np.int32)+1)@(3**np.arange(T))
    ids,back=np.unique(keys,return_inverse=True)
    back=back.reshape(keys.shape)
    events=((ids[:,None]//3**np.arange(T))%3-1).astype(np.int8)
    assert np.array_equal(events[back],ev)
    print(len(ids),'distinct pulse histories',flush=True)
    runs=[]
    def record(name,values,m=None,seed=None):
        for (nl,arm,change,y),pred in zip(labels,values):
            runs.append(dict(stage=name,density=m,seed=seed,nonlinear=nl,arm=arm,
                switch=bool(change),**score(pred,y)))
    record('analog',x.mean(-1))
    def decode(counts):
        return counts[back].mean(-1)*4/T
    record('exact',decode(events.sum(1)))
    np.savez_compressed('trace.npz',inputs=u,updates=v,events=events)
    output=dict(n=N,lanes=LANES,peak=float(abs(x).max()),distinct=len(ids),runs=runs)
    for m in [1,.5,2,3]:
        for seed in [1,2,3]:
            counts=counter_values(events,m,seed)
            pred=decode(counts)
            record('relay',pred,m,seed)
            print(m,seed,[round(max(r['error']),3) for r in runs[-10::2]],flush=True)
            if m==1:
                np.savez_compressed(f'output{seed}.npz',counts=counts,pred=pred)
        Path('scores.json').write_text(json.dumps(output,indent=1))
if __name__=='__main__':
    main()
