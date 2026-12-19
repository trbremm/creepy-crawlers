"""Passive measurements on fresh, post-growth rolling bodies. No feedback."""
import json
import networkx as nx
import numpy as np
from .embryogenesis import NAMES,grow,write,worker,MODULE,life


def beats(z,a,b):
    # Estimate carriers in one half. Look for an unforced envelope at
    # their difference in the other half. Compare a mismatched frequency.
    first,last=np.split(z,2)
    def power(x):
        return abs(np.fft.fft(x,axis=0))**2
    carriers=power(first)[1:32].argmax(axis=0)+1
    diff=abs(carriers[a]-carriers[b])
    eligible=(diff>=2)&(diff<=12)
    envelope=power(abs(last[:,a]+last[:,b]))[1:32]
    ranks=envelope.argmax(axis=0)+1
    return dict(pairs=len(a),eligible=int(eligible.sum()),
                hit=int(((diff==ranks)&eligible).sum()),
                offset=int(((diff+1==ranks)&eligible).sum()))


def measure(g,state,trace):
    graph=nx.Graph()
    graph.add_nodes_from(sorted(state['ids']))
    graph.add_edges_from((i,j) for i in graph for j in g['neighbors'][i] if j in graph)
    cells=nx.voronoi_cells(graph,g['ports'])
    owner={i:k for k,region in cells.items() for i in region}
    a,b=np.array(list(graph.edges)).T
    seam=np.array([owner[i]!=owner[j] for i,j in zip(a,b)])
    z=np.array(trace)
    z=z[:,::3]+1j*z[:,1::3]
    coarse=z.copy()
    for i in graph:
        coarse[:,i]=z[:,[i,*graph[i]]].mean(axis=1)
    def score(w):
        gap=abs(w[:,a])+abs(w[:,b])-abs(w[:,a]+w[:,b])
        return dict(across=round(float(gap[:,seam].mean()),6),
                    within=round(float(gap[:,~seam].mean()),6),**beats(w,a,b))
    return dict(fine=score(z),coarse=score(coarse))


def audit(seed):
    boards=[grow(write(),seed+10000*i) for i in range(2)]
    traces=[[],[]]
    with worker(boards,MODULE) as call:
        def tap(id,**kwargs):
            if 'sample' not in kwargs:
                return call(id=id,**kwargs)
            c=call(id=id,probe=True,**kwargs)
            traces[id].append(c.pop('pressure'))
            return c
        life(tap,seed,448)
        for i in range(2):
            state=call(id=i,save=True)
            print(json.dumps(dict(body=NAMES[i],seed=seed,
                **measure(boards[i],state,traces[i][-128:])),sort_keys=True),flush=True)


if __name__=='__main__':
    for seed in (1031,1069,1091):
        audit(seed)
