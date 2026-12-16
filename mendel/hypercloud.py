"""Bounded developmental words for Frankenbolt's first causal cloud."""
import math
from . import effort


def write(paired=False):
    return dict(format='frankenbolt-cloud-v1', paired=paired, founder=effort.write(), material=dict(
        radius=.18, dilation=.12, delay_s=.32, extension_s=.52,
        width_s=.22, adaptation_s=2.4, restoring=1.6))


def grow(card):
    limits=dict(radius=(.12,.25), dilation=(0,.16), delay_s=(.3,.5),
                extension_s=(0,.7),width_s=(.18,.28),adaptation_s=(.5,10),restoring=(0,3))
    if (not isinstance(card,dict) or set(card)!=set(write()) or card['format']!=write()['format']
            or type(card['paired']) is not bool or card['founder']!=effort.write() or not isinstance(card['material'],dict)
            or card['material'].keys()!=limits.keys()):
        raise ValueError('invalid cloud genome')
    for key,(low,high) in limits.items():
        value=card['material'][key]
        if type(value) not in (int,float) or not math.isfinite(value) or not low<=value<=high:
            raise ValueError(key)
    board=effort.grow(card['founder'])
    xyz=board['geometry']['xyz']
    centers=[[.5*(u+v) for u,v in zip(xyz[a],xyz[b])] for a,b,_ in board['bonds']]
    reach=2*(card['material']['radius']+card['material']['dilation'])
    # Candidate pairs only. The tissue determines the active support each step.
    pairs=[[[j,math.dist(a,b)**2] for j,b in enumerate(centers) if math.dist(a,b)<reach]
           for a in centers]
    board['cloud']=dict(card['material'],centers=centers,pairs=pairs,paired=card['paired'])
    return board

