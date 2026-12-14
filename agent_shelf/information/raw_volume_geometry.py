"""Frozen radial placement shared by the school and attention compiler."""
import numpy as np

# Seven ASCII bits and eight state channels are patches on successive shells.
RADII = np.arange(1,16,dtype=float)
CENTRES = np.arange(.5,16,.75)
DENSITIES = (.5,1,1.5,2,3)


def links(rng,density):
    n = round(8*density)
    fields = np.zeros((15,n,3))
    fields[np.arange(15),:,np.arange(15)%3] = RADII[:,None]
    fields += rng.normal(0,.05,fields.shape)
    cells = rng.normal(0,.05,(n,3))
    dist = np.linalg.norm(fields[None]-cells[:,None,None],axis=-1)
    return np.exp(-((dist[...,None]-CENTRES)/.68)**2).mean(2)
