"""Fresh feedback for each rolling twin. The body keeps moving across a volume reset."""
from .simmer import *
from .opponent import inputs

GROUPS=['keep','reset','yoke','empty','cut']
COUNT=8


def batch(c,K,F,seed,lengths,bend,names):
    h=Pool(c,K,F,seed,lengths,bend,[s=='cut' for s in names],'cpu')
    h.modes=[str(i//2) for i in range(len(names))]
    h.reset_group=torch.tensor([s=='reset' for s in names])
    h.resets=torch.zeros(len(names),dtype=torch.long)
    h.yoke=([i for i,s in enumerate(names) if s=='yoke'],[i for i,s in enumerate(names) if s=='reset'])
    for k in ['x','v','fast','slow']:
        setattr(h,k,getattr(h,k).unsqueeze(0).repeat(len(names),1,1,1))
    return h


def train(c,h,seed,blocks,grow):
    rng=np.random.default_rng(seed+11)
    order=rng.permutation([0,1]*(blocks//2))
    n=len(h.rest)
    body=Body(c.board)
    resets=[]
    trace=[]
    try:
        body.call(reset=n)
        for b,wave in enumerate(inputs(seed,blocks,not grow)):
            wave[:,1]*=1-2*order[b]
            for t,force in enumerate(torch.tensor(wave,dtype=torch.float32)):
                h.excite(force)
                h.breathe()
                pull=h.port(h.rest,body.drive).tolist()
                hold=[32<=t<37 and i%2==int(order[b]) for i in range(n)]
                reply=body.call(pull=pull,hold=hold)
                dose=torch.tensor([r[0] for r in reply])
                if dose.max()>0:
                    h.yield_local(dose,grow)
                    if grow and h.last_reset.any():
                        ids=torch.where(h.last_reset)[0].tolist()
                        assert h.rest[ids].count_nonzero()==0 and h.displacement[ids].count_nonzero()==0
                        body.call(clearActivity=ids)
                        resets.append([42*b+t,ids])
                if b in [0,blocks-1] and t in [0,34,41]:
                    trace.append(dict(step=b*42+t,pull=pull,body=reply))
            if b in [7,23,47,95]:
                print('block',b+1,flush=True)
        rows=probe(body,h,seed)
        return dict(outcomes=rows,scores=describe(rows),resets=resets,trace=trace,
                    jammed=h.jammed.tolist(),lengths=h.lengths.tolist())
    finally:
        body.close()


@torch.no_grad()
def run(path,inherited=None):
    torch.set_num_threads(1)
    K,F,_,_=anatomy()
    c=Unary(F)
    names=GROUPS*COUNT
    names=[s for s in names for _ in range(2)]
    if inherited is None:
        lengths,bend=births(c)
        initial=np.repeat(lengths[:COUNT,[0,0,0,3,2]].reshape(-1,2),2,axis=0)
        noise=np.repeat(bend[:COUNT,0],2*len(GROUPS),axis=0)
        h=batch(c,K,F,SEED+40,initial,noise,names)
        parent=train(c,h,SEED+40,96,True)
        parent['initial']=initial.tolist()
        parent['groups']=names
        inherited=[c.write(a) for a in parent['lengths']]
        parent['texts']=inherited
        save(path/'live.json',parent)
    born=[c.read(s) for s in inherited]
    h=batch(c,K,F,SEED+80,born,np.zeros((len(names),len(K))),names)
    child=train(c,h,SEED+80,8,False)
    assert child['lengths']==born and not child['resets']
    return child


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    save(path/'child.json',run(path))

