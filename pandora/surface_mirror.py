"""Fresh paired waves. Both volumes see both sources, with a reversible seam."""
from .surfaces import np, anatomy, expose, streams, decode, save, Path


def run(seed):
    K,F,_,_=anatomy()
    m,_=expose(K,F,seed)
    rng=np.random.default_rng(seed+179)
    # Control, right reversal, two reversals on right, left reversal,
    # mismatched sister, fixed material pair.
    ms=np.stack([m,m,m,m,m*rng.uniform(.97,1.03,len(m)),np.ones_like(m),np.ones_like(m)])
    signs=np.array([[1,1],[1,-1],[1,1],[-1,1],[1,-1],[1,1],[1,-1]])
    f,read,y=streams(seed)
    middle=F.sum(0)==0
    u=np.zeros_like(ms);p=u.copy()
    snapshots=[];j=0
    for t,force in enumerate(f):
        p*=.92
        p+=(signs*force)@F-u@K
        u+=p/ms
        if t==read[j]:
            np.testing.assert_array_equal(u[0],u[2])
            np.testing.assert_array_equal(u[1],-u[3])
            snapshots.append((u*u+(p/ms)**2)[:,middle])
            j+=1
    a=np.array(snapshots)
    return {key:decode(x,y) for key,x in {
        'ordinary':a[:,0], 'one_seam':a[:,0]-a[:,1], 'both_inputs_same':a[:,0]-a[:,2],
        'reverse_left':a[:,0]-a[:,3], 'mismatch':a[:,0]-a[:,4],
        'fixed_pair':a[:,5]-a[:,6], 'sum':a[:,0]+a[:,1]}.items()}


if __name__=="__main__":
    import sys
    rows=[run(i) for i in range(1301,1317)]
    summary={k:np.sum([r[k] for r in rows],axis=0).tolist() for k in rows[0]}
    print(summary)
    save(Path(sys.argv[1])/'mirror.json',dict(summary=summary,rows=rows))
