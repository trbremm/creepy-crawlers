"""One reflection-symmetric wave cloud versus two independently evolved paths."""
from .surfaces import np, anatomy, streams, decode, save, Path, DAMP


def run(seed):
    K,_,x,_=anatomy()
    order=np.argsort(x)
    n=len(x)
    reverse=np.arange(n)
    reverse[order]=order[::-1]
    even,odd=order[:11],order[11:22]
    read=order[22:n//2]
    partner=reverse[read]
    F=np.zeros((2,n))
    F[0,even]=F[0,reverse[even]]=1
    F[1,odd]=1
    F[1,reverse[odd]]=-1
    symmetric=(K+K[reverse][:,reverse])/2
    np.testing.assert_array_equal(symmetric[reverse][:,reverse],symmetric)
    np.testing.assert_array_equal(F[:,reverse],F*np.array([[1],[-1]]))
    assert not F[:,read].any() and not F[:,partner].any()
    # Row zero alone supplies the shared experiment. Row one is independent
    # ground truth. Row two uses the original asymmetric contact stiffness.
    f,when,y=streams(seed)
    signs=np.array([[1,1],[1,-1],[1,1]])
    u=np.zeros((3,n)); v=u.copy()
    snapshots=[]; j=0; err=0.
    for t,pair in enumerate(f):
        v*=DAMP
        v+=(signs*pair)@F
        v[:2]-=u[:2]@symmetric
        v[2]-=K@u[2]
        u+=v
        err=max(err,abs(u[0,reverse]-u[1]).max(),abs(v[0,reverse]-v[1]).max())
        if t==when[j]:
            snapshots.append(u*u+v*v)
            j+=1
    assert err<1e-10
    a,b,c=np.array(snapshots).transpose(1,0,2)
    shared=a[:,read]-a[:,partner]
    double=a[:,read]-b[:,read]
    assert np.allclose(shared,double,rtol=0,atol=1e-10)
    rng=np.random.default_rng(seed+381)
    perm=rng.permutation(len(read))
    changed=shared.copy()
    changed[128:]=changed[128:,perm]
    recovered=changed.copy()
    recovered[128:]=recovered[128:,np.argsort(perm)]
    np.testing.assert_array_equal(shared,recovered)
    outputs={k:decode(value,y) for k,value in {
        'shared':shared,'double':double,'asymmetric':c[:,read]-c[:,partner],
        'sum':a[:,read]+a[:,partner],'one_side':a[:,read],
        'wrong_partner':a[:,read]-a[:,partner[perm]],
        'permanent_rename':shared[:,perm],'changed':changed,'repaired':recovered,
        'unaddressed':np.sort(shared,axis=1)}.items()}
    assert outputs['shared']==outputs['double']==outputs['permanent_rename']==outputs['repaired']
    return dict(seed=seed,max_error=float(err),scores=outputs)


if __name__=='__main__':
    import sys
    rows=[run(i) for i in range(1401,1417)]
    summary={k:np.sum([r['scores'][k] for r in rows],axis=0).tolist() for k in rows[0]['scores']}
    print(summary,max(r['max_error'] for r in rows))
    save(Path(sys.argv[1])/'shared.json',dict(summary=summary,rows=rows))
