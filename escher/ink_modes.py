"""Numerical reference only. python -m escher.ink_modes OUT [--input samples.json]"""
import argparse
import json
from pathlib import Path
import numpy as np


def blocks(n):
    """Slot 0 carries the constant. Split boundaries address all other slots."""
    if n < 1:
        raise ValueError("empty axis")
    def divide(lo,hi):
        if hi-lo>1:
            mid=(lo+hi)//2
            yield lo,mid,hi
            yield from divide(lo,mid)
            yield from divide(mid,hi)
    return list(divide(0,n))


def pair(u,v,left,right):
    a=np.sqrt(left/(left+right))
    b=np.sqrt(right/(left+right))
    return a*u+b*v,b*u-a*v


def targets():
    # Normalized input contacts, block sizes, sum and signed difference.
    cases=[]
    for m,n in [(1,1),(2,2),(1,2),(3,4),(37,38)]:
        for u,v in [(0,0),(1,0),(0,1),(1,1),(-1,1),(.25,-.75),(-.75,.25)]:
            s,d=pair(u,v,m,n)
            cases.append(dict(widths=[m,n],input=[u,v],output=[s,d]))
    return cases


def transform(values,inverse=False):
    """Weighted Haar, preserving odd lengths. Axes are y,x or t,y,x."""
    x=np.array(values,dtype=float,copy=True)
    if x.ndim not in (2,3) or not np.isfinite(x).all():
        raise ValueError("finite image or film required")
    axes=list(range(x.ndim))
    for axis in (axes[::-1] if inverse else axes):
        plane=np.moveaxis(x,axis,0)
        tree=blocks(len(plane))
        for lo,m,hi in (tree if inverse else reversed(tree)):
            plane[lo],plane[m]=pair(plane[lo],plane[m],m-lo,hi-m)
    return x


def encode(values):
    c=transform(values)
    ids=np.argwhere(c!=0)
    return dict(shape=list(c.shape),axes=["t","y","x"][-c.ndim:],
                coefficients=[[*map(int,i),float(c[tuple(i)])] for i in ids])


def decode(data):
    c=np.zeros(data["shape"])
    for *idx,w in data["coefficients"]:
        c[tuple(idx)]=w
    return transform(c,True)


def ink(path):
    xy=np.array(path)
    x,y=(xy-xy.min(axis=0)).T
    out=np.zeros((len(x),max(y)+1,max(x)+1))
    out[np.arange(len(x)),y,x]=1
    return out


def example(path):
    x=ink(path)
    c=transform(x)
    assert np.max(abs(transform(c,True)-x))<1e-11
    assert abs(np.sum(c*c)-np.sum(x*x))<1e-10
    assert np.max(abs(c[0]*np.sqrt(len(x))-transform(x.sum(0))))<1e-10
    # A joint space-time coefficient with nontrivial support in each axis.
    trees=[{m:(a,b) for a,m,b in blocks(n)} for n in x.shape]
    idx=np.array(np.unravel_index(abs(c[1:,1:,1:]).argmax(),c[1:,1:,1:].shape))+1
    pos=tuple(idx)
    support=[tree[i] for tree,i in zip(trees,idx)]
    outside=np.ones(x.shape,bool)
    outside[tuple(slice(a,b) for a,b in support)]=False
    delta=np.zeros_like(c)
    delta[pos]=c[pos]
    edit=transform(c-delta,True)
    err=edit-x
    assert np.max(abs(err[outside]))<1e-11
    assert np.max(abs(err.sum(0)))<1e-11
    assert abs(np.sum(err**2)-c[pos]**2)<1e-11
    assert np.max(abs(edit+transform(delta,True)-x))<1e-11
    return dict(slot=idx.tolist(),weight=float(c[pos]),support=support,
                changed=int((abs(err)>1e-10).sum()),loss=float(np.sum(err**2)),
                reconstruction=float(np.max(abs(decode(encode(x))-x))))


def align(path):
    # Three known loop joins on the way out and back. No order labels.
    v=np.diff(path,axis=0)
    cuts=[i for i,(x,y) in enumerate(path) if y==0 and x%10==0]
    if len(cuts)!=7:
        raise ValueError("expected six arcs")
    out=np.zeros((6,22,2))
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        out[j,:b-a]=v[a:b]
    return out


def compose(arcs):
    # This fixture has no rests. Reject interior holes or impossible steps.
    if not np.all(np.isin(arcs,[-1,0,1])):
        return None
    moves=[]
    for row in arcs:
        n=int(np.any(row,axis=1).sum())
        if np.any(row[n:]):
            return None
        moves.extend(row[:n])
    return np.cumsum([[0,0],*moves],axis=0)


def study(shape,coupled=False):
    from pandora.escher_time import trace,ORDERS
    paths=[trace(shape,(a,b^a if coupled else b,c)) for a,b,c in ORDERS]
    whole=np.diff(paths,axis=1)
    local=np.stack([align(p) for p in paths])
    assert all(np.array_equal(compose(a),p) for a,p in zip(local,paths))
    # Normalized Walsh contrasts in binary mask order 000,001,...,111.
    h=(-1.)**(np.array(ORDERS)@np.array(ORDERS).T)
    def score(data,rejoin):
        v=data.reshape(8,-1)
        w=h@v/8
        assert np.array_equal(h@w,v)
        power=np.sum(w**2,axis=1)
        assert np.isclose(power.sum(),np.sum(v*v)/8)
        share=power[[3,5,6,7]].sum()/power[1:].sum()
        # Separate prediction test. Only baseline and isolated flips are read.
        hits=0
        for i in (3,5,6,7):
            guess=data[0]+sum(data[j]-data[0] for j in (1,2,4) if j&i)
            hits+=int(np.array_equal(rejoin(guess),paths[i]))
        return dict(power=power.tolist(),interaction=float(share),exact=hits)
    return dict(shape=shape,globalClock=score(whole,lambda v:np.cumsum([[0,0],*v],axis=0)),
                jointClock=score(local,compose))


def run(out):
    from pandora.escher_time import SHAPES,trace,ORDERS
    paths=[trace((5,3,2),b) for b in ORDERS]
    films=[transform(ink(p)) for p in paths]
    assert all(np.allclose(f[0],films[0][0]) for f in films)
    assert len({tuple(np.round(f[1:].ravel(),10)) for f in films})==8
    results=dict(cut=example(paths[2]),single=[study(s) for s in SHAPES],
                 coupled=[study(s,True) for s in SHAPES])
    for key in ("single","coupled"):
        for clock in ("globalClock","jointClock"):
            rows=[r[clock] for r in results[key]]
            print(key,clock,sum(r["exact"] for r in rows),np.mean([r["interaction"] for r in rows]))
    print(results["cut"])
    (out/"contacts.json").write_text(json.dumps(targets(),indent=2)+"\n",encoding="utf8")
    (out/"scores.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")
    (out/"sample.json").write_text(json.dumps(encode(ink(paths[2])),separators=(",",":"))+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--input",type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.input:
        data=encode(json.loads(args.input.read_bytes()))
        (args.out/"modes.json").write_text(json.dumps(data)+"\n",encoding="utf8")
    else:
        run(args.out)
