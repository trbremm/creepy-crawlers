"""Control pulse counts and vary source timing without retraining."""
from replay import *

def matched(raw,models=MODELS):
    all_events=np.ones_like(raw,bool)
    yield 'instant',0,all_events
    delay=np.zeros_like(raw,bool)
    delay[:,0]=True
    # Sample B's new data after four ticks, even when the source is irregular.
    changes=np.flatnonzero(np.diff(raw[:,1])!=0)+1
    delay[0,1]=True
    delay[changes+4,1]=True
    yield 'four',0,delay
    for m in models:
        n=m['seed']
        ev=ticks(np.array(m['theta']),features(raw))
        yield 'learned',n,ev
        shifted=ev.copy()
        shifted[1:]=np.roll(ev[1:],3,axis=0)
        even=np.zeros_like(ev)
        for j in range(2):
            count=int(ev[:,j].sum())
            even[(np.arange(count)*len(ev))//count,j]=True
        for name,arm in [('shifted',shifted),('even',even)]:
            assert np.array_equal(ev.sum(0),arm.sum(0))
            assert arm[0].all()
            yield name,n,arm

def panel():
    data=[]
    for k,kind in enumerate(('random','smooth')):
        for i in range(12):
            seed=97021+12*k+i
            w,p=source(seed,kind,i)
            for jitter in [False,True]:
                pos=np.arange(N)*T
                if jitter:
                    pos[1:]+=np.random.default_rng(700000+seed).integers(0,4,N-1)
                    pos[40]=40*T
                raw=w[np.searchsorted(pos,np.arange(N*T),side='right')-1]
                target=raw.reshape(N,T,2).mean(axis=1)
                data.append((kind+('-jitter' if jitter else '-aligned'),i,target,p,raw,list(matched(raw))))
    return data

if __name__=='__main__':
    rows=evaluate(panel(),'transfer.json')
    summary(rows)
