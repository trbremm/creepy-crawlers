"""One small surface. Train on axis tilts, never on a rock."""
import json
import numpy as np
from .artist_pair import offline,ROOT,SEEDS,save

HOME=ROOT/"escher/pebble"


def stone():
    y,x=np.mgrid[:18,:24]
    x=x-11.2
    y=y-9.2
    # Intersect a rounded cap with tilted fracture planes.
    z=np.minimum.reduce([6.7-.048*x*x-.085*y*y+.14*x*y/4,
        14+1.4*x+.45*y, 14-1.42*x+.65*y, 10+1.48*y-.12*x,
        10-1.68*y-.14*x, 12-.92*x-1.13*y, 11+.8*x-1.1*y,
        5.3+.32*x+.48*y, 6.4-.45*x+.13*y])
    z=np.maximum(z,0)
    dy,dx=np.gradient(z)
    length=np.sqrt(dx**2+dy**2+1)
    ids=np.flatnonzero(z)
    signals=np.stack([-dx/length,-dy/length],axis=-1).reshape(-1,2)[ids]
    return ids.tolist(),signals


def tones(a):
    return np.clip(np.floor(2.5+2.7*a),0,4).astype(int)


def school(seed):
    lamps=[[-.8,-.6],[.8,-.6]]
    lessons=[dict(input=v,output=o,widths=[1,1]) for v,o in
             [([1,0],[-.8,.8]),([0,1],[-.6,-.6])]]
    frozen,birth=offline(seed,[dict(lessons=lessons*16,cut={"freeze":k}) for k in (False,True)])
    ids,s=stone()
    exam=[dict(saved=birth if mode=="birth" else frozen,signals=s.tolist(),
               cut=dict(raw=True,split=mode=="split")) for mode in ("trained","birth","split")]
    results=offline(seed,exam)
    assert offline(seed,exam[:1])==results[:1]
    reference=s@np.array(lamps).T
    scores={}
    for mode,test in zip(("trained","birth","split"),results):
        a=np.array(test["signals"])
        t=tones(a)
        scores[mode]=dict(mae=float(np.abs(a-reference).mean()),
            exact=int(np.sum(t==tones(reference))),changed=int(np.sum(t[:,0]!=t[:,1])))
        if mode=="trained":
            assert np.max(np.abs(a-reference))<1e-6
        if mode=="split":
            assert not a.any()
    if seed==11:
        save(HOME/"stone.json",dict(ids=ids,signals=s.tolist(),frozen=frozen,birth=birth,
                                    expected=tones(reference).tolist()))
    return scores


if __name__=="__main__":
    HOME.mkdir(exist_ok=True,parents=True)
    data={s:school(s) for s in SEEDS}
    print(len(stone()[0]),data)
    save(HOME/"scores.json",data)
