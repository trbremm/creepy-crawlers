"""Frankenbolt random unary starts. Only the screen uses a fixed body trace."""
from .tips import episode, probe, Body, anatomy, save, describe, Path, json, np, torch
from mendel.unary import Unary
from volumes.unary import Chain
from volumes.simmer import Pool

GOAL="Let's try lots of randomness in the beginning. Let's do many gene pulls and let them simmer. Go big"
SEED=2124
N=2048
LABELS=['random','rebent','cut','empty']


def births(c):
    rng=np.random.default_rng(SEED)
    lengths=[]
    for total in rng.integers(2,25,N):
        left=int(rng.integers(2,size=total).sum())
        counts=c.read(c.write([left,int(total)-left]))
        lengths.append([counts,counts,counts,[0,0]])
    delta=rng.uniform(-.18,.18,(N,2,len(c.board['bonds']))).astype('float32')
    delta[:,:,list(set(range(delta.shape[2]))-c.allowed)]=0
    return np.array(lengths),delta[:,[0,1,0,0]]


def trace(c,K,F):
    body=Body(c.board)
    h=Chain(c,K,F,SEED,['live','live'],['|','|'])
    rows=[]
    def record(*args,**kw):
        reply=original(*args,**kw)
        if 'pull' in kw:
            rows.append((h.strain.flatten().clone(),reply[0][0]))
        return reply
    original=body.call
    body.call=record
    try:
        _,audit=episode(body,h,SEED,96,True)
        return torch.stack([x for x,d in rows]),np.array([d for x,d in rows]),audit
    finally:
        body.close()


def snapshot(h):
    if not torch.isfinite(h.displacement).all() or not torch.isfinite(h.rest).all():
        raise ValueError('unstable pool')
    def array(t):
        return t.cpu().numpy().reshape(N,4,-1)
    return dict(lengths=array(h.lengths),rest=array(h.rest),loops=array(h.loops),
                jammed=array(h.jammed),rna=array(h.rna))


def check(c,K,F):
    # Compare against the earlier scalar implementation, including a growing empty start.
    texts=['......|....','...|.....','|']
    a=Chain(c,K,F,SEED,['live','cut','live'],texts)
    b=Pool(c,K,F,SEED,[c.read(s) for s in texts],np.zeros((3,len(K))),[False,True,False],'cpu')
    for t in range(100):
        a.excite(torch.tensor([.1,.1]) * np.cos(.45*t).item())
        b.strain=a.strain
        for h in [a,b]:
            h.breathe()
            if t%12==10:
                h.yield_local(torch.tensor([.8]*3),True)
        torch.testing.assert_close(a.rna,b.rna,atol=.00002,rtol=0)
        assert [c.read(s) for s in a.texts]==b.lengths.tolist()


@torch.no_grad()
def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    torch.set_num_threads(1)
    K,F,_,signature=anatomy()
    c=Unary(F)
    check(c,K,F)
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/'request.json',dict(operation='pandora/simmer.py',request=request,host=signature,
         hardware=False,seed=SEED,conditions=LABELS))
    strain,dose,audit=trace(c,K,F)
    save(path/'source.json',audit)
    np.savez_compressed(path/'trace.npz',strain=strain.numpy(),dose=dose)
    lengths,bend=births(c)
    h=Pool(c,K,F,SEED,lengths.reshape(-1,2),bend.reshape(-1,len(K)),[False,False,True,False]*N,'cuda')
    strain=strain.cuda()
    for i in range(len(dose)+1):
        if i in [0,42*8,42*24,42*48,42*96]:
            np.savez_compressed(path/f'{i//42}.npz',**snapshot(h))
            print(i//42,float(h.loops.float().mean()),int(h.jammed.sum()),flush=True)
        if i==len(dose):
            break
        h.strain=strain[i]
        h.breathe()
        if dose[i]>0:
            h.yield_local(float(dose[i])*torch.ones(len(h.rest),device='cuda'),True)
    from . import simmer_reset, simmer_live
    simmer_reset.replay(path)
    save(path/'child.json',simmer_live.run(path))
    return dict(families=N,ticks=len(dose))


def verify(folder):
    from .simmer_live import run
    path=Path(folder)
    torch.set_num_threads(1)
    K,F,_,signature=anatomy()
    c=Unary(F)
    check(c,K,F)
    assert signature==json.loads((path/'request.json').read_bytes())['host']
    length,bend=births(c)
    with np.load(path/'0.npz') as data:
        np.testing.assert_array_equal(length,data['lengths'])
        np.testing.assert_array_equal(bend,data['rest'])
    p=json.loads((path/'live.json').read_bytes())
    assert p['scores']==describe(p['outcomes'])
    assert p['texts']==[c.write(x) for x in p['lengths']]
    assert run(path,p['texts'])==json.loads((path/'child.json').read_bytes())
    return dict(rebuilt_starts=N*4, cold_births=len(p['texts']))

