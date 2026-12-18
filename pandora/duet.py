"""Paired graph and tissue assay. python -m pandora.duet OUT"""
from itertools import product
from pathlib import Path
import json
import math
import random
import sys
import numpy as np
from davinci.ink_graph import anatomy, shutters, smooth, route, genome
from escher.ink_modes import blocks, transform
from .artist_pair import offline, save, SEEDS

GAINS=dict(contour=.25,material=1.35,texture=.1)


def specimen(n):
    rng=random.Random(310+n)
    xy=[(j*100,0) for j in range(n+1)]
    arcs=[]
    for j in range(n):
        arcs.append([])
        for side in (-1,1):
            count=rng.randint(6,12)
            line=[j]
            for i in range(1,count+1):
                u=i/(count+1)
                line.append(len(xy))
                xy.append((100*(j+u),side*(23+j%3*3)*math.sin(math.pi*u)))
            arcs[j].append(line+[j+1])
    ids=list(range(len(xy)))
    rng.shuffle(ids)
    xy=[xy[ids.index(i)] for i in range(len(ids))]
    arcs=[[[ids[i] for i in p] for p in pair] for pair in arcs]
    edges=[(a,b) if rng.random()<.5 else (b,a) for layer in arcs for p in layer for a,b in zip(p,p[1:])]
    rng.shuffle(edges)
    channels=[[rng.uniform(-3,3),rng.uniform(.25,.68)] for _ in xy]
    return xy,edges,channels,arcs


def world(arcs,order):
    # Independent reference, traversing both whole strokes on a shared clock.
    paths=[[i for j,b in enumerate(order) for i in arcs[j][b^side][1:-1]] for side in (0,1)]
    clock={}
    time=0
    for p in paths:
        for i in p:
            time+=1+(i%5)*.11
            clock[i]=time
        time+=2.5
    return paths,clock


def oracle(channels,ids,gains):
    out=np.array(channels)
    code=transform(out[ids].T[:1])
    pigment=transform(out[ids].T[1:])
    pigment[0,0]*=gains.get("material",1)
    for a,m,b in blocks(len(ids)):
        if b-a<=4:
            code[0,m]*=gains.get("contour",1)
            pigment[0,m]*=gains.get("texture",1)
    out[ids]=np.vstack([transform(code,True),transform(pigment,True)]).T
    return out


def panel():
    for n in range(2,7):
        xy,edges,channels,arcs=specimen(n)
        pin,end=arcs[0][0][0],arcs[-1][0][-1]
        layers=anatomy(edges,pin,end)
        assert layers==anatomy([(b,a) for a,b in reversed(edges)],pin,end)
        rival=smooth(layers,xy)
        for tail in product(range(2),repeat=n-1):
            order=(0,*tail)
            paths,t=world(arcs,order)
            windows=[[t[i] for i in gate] for gate in shutters(layers)]
            yield dict(n=n,order=order,paths=paths,layers=layers,xy=xy,channels=channels,
                       windows=windows,rival=rival)


def assay(seed,out):
    saved=json.loads((out/f"{seed}-contacts.json").read_bytes())
    cases=list(panel())
    windows=[w for c in cases for w in c["windows"]]
    jobs=[dict(saved=saved,cut=dict(power=True,**cut),gates=data) for data,cut in [
        (windows,{}),([[-v for v in row] for row in windows],{}),(windows,{"pool":True}),
        (windows,{"split":True}),([[a,b,d,c] for a,b,c,d in windows],{})]]
    joined,rev,pool,seam,swap=offline(seed,jobs)
    assert joined==rev and all(x is None for x in pool+seam)
    assert all(a!=b for a,b in zip(joined,swap,strict=True))
    assert joined==[int((a-b)*(c-d)<0) for a,b,c,d in windows]
    scores=dict(cases=len(cases),graph=0,joint=0,wrongClock=0,edit=0,ordered=0)
    tests=[]
    artwork=[]
    offset=0
    for c in cases:
        size=c["n"]-1
        flips=joined[offset:offset+size]
        offset+=size
        paths,layers=c["paths"],c["layers"]
        primary=paths[0][0]
        scores["graph"]+=route(layers,primary,c["rival"])==paths[0]
        scores["joint"]+=route(layers,primary,flips)==paths[0]
        scores["wrongClock"]+=route(layers,primary,[1-flips[0]]+flips[1:])==paths[0]
        # Both routes, same geometry, local responses and gain.
        for i,ids in enumerate(paths):
            recipe=genome(layers,ids[0],flips,**GAINS)
            tests.append((c,i,recipe,"live"))
        scrambled=dict(recipe,route=sorted(recipe["route"]))
        tests.append((c,1,scrambled,"unordered"))
        if c["n"]==5 and c["order"]==(0,1,1,0,1):
            for name,value in GAINS.items():
                tests.append((c,0,genome(layers,primary,flips,**{name:value}),name))
            tests.append((c,0,genome(layers,primary,c["rival"],**GAINS),"smooth"))
    tasks=[dict(saved=saved,cut=dict(power=True),painting=dict(recipe=p,channels=c["channels"]))
           for c,i,p,label in tests]
    result=offline(seed,tasks)
    assert offline(seed,tasks[:2])==result[:2]
    max_error=0.
    for (c,i,p,label),pixels in zip(tests,result,strict=True):
        ids=c["paths"][i]
        expected=oracle(c["channels"],ids,p)
        error=float(np.max(abs(expected-pixels)))
        if label=="unordered":
            scores["ordered"]+=int(error<1e-10)
            continue
        if label!="smooth":
            max_error=max(max_error,error)
            mask=sorted(set(range(len(pixels)))-set(ids))
            assert np.array_equal(np.array(c["channels"])[mask],np.array(pixels)[mask])
            assert error<1e-10
            if label=="live":
                scores["edit"]+=1
        if c["n"]==5 and c["order"]==(0,1,1,0,1):
            artwork.append(dict(label=label,side=i,recipe=p,pixels=pixels))
            fixture=dict(xy=c["xy"],layers=c["layers"],channels=c["channels"],edits=artwork)
    scores["maxError"]=max_error
    assert scores["joint"]==62 and scores["graph"]==5 and scores["wrongClock"]==0
    save(out/f"{seed}-route.json",dict(signs=joined,swap=swap,art=fixture))
    print(seed,scores,flush=True)
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    save(out/"duet.json",{s:assay(s,out) for s in SEEDS})
