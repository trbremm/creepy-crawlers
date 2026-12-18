"""Fit signed now and delayed ports on a shared four-slice geometry."""
import numpy as np
from . import chorus
from volumes.chorus_choice import compile_cloud, sense


def develop(g):
    net=compile_cloud(chorus.grow(g['cloud']),'arrow')
    n=len(net['inp'])
    # Six separate states share anatomy. Differential encoding cancels
    # the cloud's bias at rest. No motion policy or outcome labels.
    rng=np.random.default_rng([g['cloud']['seed'],431])
    stream=rng.uniform(-1,1,3072)
    stream[rng.random(len(stream))<.45]=0
    x=np.zeros((2,n))
    features=np.empty((len(stream),n))
    for t,u in enumerate(stream):
        x=sense(net,x,np.array([u,-u]),0.,np.zeros_like(x))
        features[t]=(x[0]-x[1])/2
    d=g['delay']
    a=features[d:]
    gram=a.T@a
    ports=np.linalg.solve(gram+np.eye(n)*1e-4*np.trace(gram)/n,
                          a.T@np.column_stack((stream[d:],stream[:-d])))
    return dict(g,**{k:net[k].tolist() for k in ('idx','w','bias','inp')},ports=ports.tolist())
