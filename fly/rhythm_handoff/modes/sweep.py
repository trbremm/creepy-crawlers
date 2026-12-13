"""Probe all within-cycle change points and bypass the Pascal fan."""
from modes import *

def direct(frames,nl):
    a=frames[:,:,::2]
    return np.tanh(np.tanh(a)) if nl else a

def main():
    tr=np.load('trace.npz')
    u,v=tr['inputs'],tr['updates']
    data=[]
    labels=[]
    for path,prop in [('tree',tree),('bypass',direct)]:
        for arm in ARMS:
            for cut in range(1,9):
                x=np.repeat(u[:,:,None],T,axis=2)
                x[:,1,cut:]=v[:,1,None]
                z=signals(x,arm,True,prop)
                data.append(z[:,:,0])
                labels.append((path,arm,cut))
    x=np.stack(data)
    assert abs(x).max()<4
    ev=pulses(x)
    ids,back=np.unique((ev.astype(np.int32)+1)@(3**np.arange(T)),return_inverse=True)
    events=((ids[:,None]//3**np.arange(T))%3-1).astype(np.int8)
    back=back.reshape(ev.shape[:-1])
    assert np.array_equal(events[back],ev)
    out=[]
    def measure(stage,vals):
        for (path,arm,cut),(pair,solo) in zip(labels,vals):
            out.append(dict(path=path,arm=arm,cut=cut,stage=stage,
                leak=float(np.mean((pair-solo)**2)**.5)))
    measure('analog',x.mean(-1))
    for seed in [1,2,3]:
        counts=counter_values(events,1,seed)
        measure(seed,counts[back].mean(-1)*4/T)
    Path('sweep.json').write_text(json.dumps(out,indent=1))
    for path in ('tree','bypass'):
        for arm in ARMS:
            print(path,arm,[round(np.mean([r['leak'] for r in out if r['arm']==arm and r['path']==path and r['cut']==i and r['stage']!='analog']),4) for i in range(1,9)])

if __name__=='__main__':
    main()
