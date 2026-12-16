"""A stack of concurrent interference grids. No exam outcomes or ranking."""
from itertools import combinations
import numpy as np
from .recursive_cross import cross,unit

PAIRS=list(combinations(range(5),2))


def seed_grids(prefix,links,shape):
    sources=[]
    for p in prefix:
        own=np.zeros(len(links))
        own[p]=1
        # A site can emit even if no neighbours have been encountered.
        sources.append(unit(own+links[p]).reshape(shape))
    grids=np.array([cross(sources[i],sources[j]).ravel() for i,j in PAIRS])
    return grids/grids.max(axis=1,keepdims=True)


class Pool:
    def __init__(self,cfg,initial):
        self.cfg=cfg
        self.x=initial.copy()
        self.v=np.zeros_like(initial)
        self.rest=np.zeros_like(initial)
        self.k=np.resize(cfg["stiffness"],initial.shape[1])[None,:,None]
        self.mask=initial>0
        self.degree=self.mask.sum(axis=1,keepdims=True)
        self.norm=np.sqrt((initial**2).sum(axis=2))

    def copy(self,idx):
        other=object.__new__(Pool)
        other.cfg=self.cfg
        other.k=self.k
        for key in ("x","v","rest","mask","degree","norm"):
            setattr(other,key,getattr(self,key)[idx].copy())
        return other

    def amplitude(self):
        return np.sqrt((self.x**2).sum(axis=2))/self.norm

    def step(self,coupled=True,plastic=True,mute=None):
        s=self.cfg
        # Each cell meets only other active sheets at the same address.
        # Pairwise spring forces sum to zero. A cut leaves local springs intact.
        force=-self.k*(self.x-self.rest)
        if coupled:
            # A silenced sender contributes zero, keeping all spring coefficients fixed.
            total=self.x.sum(axis=1,keepdims=True)
            if mute is not None:
                total-=self.x[np.arange(len(self.x)),mute,None,:]
            shared=total/np.maximum(self.degree,1)
            force+=s["coupling"]*(shared-self.x)*self.mask
        if "spread" in s:
            # Lateral springs along shared material rows and structural columns.
            z=self.x.reshape(*self.x.shape[:2],*s["shape"])
            m=self.mask.reshape(z.shape)
            lateral=np.zeros_like(z)
            for axis in (2,3):
                local=z.sum(axis=axis,keepdims=True)/np.maximum(1,m.sum(axis=axis,keepdims=True))
                lateral+=local-z
            force+=s["spread"]*lateral.reshape(self.x.shape)*self.mask
        self.v=(1-s["drag"])*self.v+force
        self.x+=self.v
        if plastic:
            strain=self.x-self.rest
            excess=np.sign(strain)*np.maximum(abs(strain)-s["yield_point"],0)
            self.rest=np.clip(self.rest+s["rate"]*excess,-s["limit"],s["limit"])

    def field(self,coherent=True):
        if coherent:
            return self.x.sum(axis=1)**2
        return (self.x**2).sum(axis=1)

    def receive(self,choice,grade):
        # Same scalar feedback on every participating sheet at the proposed site.
        ix=np.arange(len(choice))
        self.v[ix,:,choice]+=self.cfg["feedback"]*grade[:,None]*self.mask[ix,:,choice]
