"""A material cylinder determines the apertures visible to a search."""
from random import Random
import numpy as np
from hyper_shelf.material import Material
from mendel.guilds import propose


class Surface:
    def __init__(self,board,plastic=True,exchange=True):
        self.board=board
        self.origin=np.array(board["xyz"])
        self.tissue=Material(self.origin,plastic=plastic)
        self.exchange=exchange
        self.deform(self.tissue.rest)

    def deform(self,shape):
        self.xyz=self.origin.copy()
        self.xyz[:,:2]*=np.exp(-self.board["compression"]*shape[:,None])
        if self.exchange:
            self.tissue.d2=((self.xyz[:,None]-self.xyz)**2).sum(-1)
        else:
            self.tissue.d2.fill(100.)
        self.aperture=(self.board["radius"]**2/(self.xyz[:,:2]**2).sum(-1)).reshape(self.board["shape"])

    def restore(self,state):
        self.tissue.restore(state)
        self.deform(self.tissue.bend)

    def push(self,load):
        self.tissue.advance(load,self.board["dwell"])
        self.deform(self.tissue.bend)

    def load(self,design,path):
        pressure=np.zeros(self.board["shape"])
        base=design[0,0,:2].mean()
        for p in path:
            error=design[p][:2].mean()
            pressure[p]=np.tanh(self.board["sensitivity"]*(base-error)/max(base,1e-12))
        return pressure.ravel()

    def panel(self,design,seed):
        # Subdivide the original uniform draw, preserving its RNG and its
        # exact candidate when every surviving aperture has the same size.
        jitter=Random(seed+10000000)
        def select(free,original,t):
            w=[self.aperture[p] for p in free]
            if min(w)==max(w):
                return original
            x=(free.index(original)+jitter.random())*sum(w)/len(w)
            for p,size in zip(free,w):
                x-=size
                if x<0:
                    return p
            return free[-1]
        return propose(self.board["explorer"],design,seed,select)
