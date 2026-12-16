"""An explorer grows and prunes its own graph from co-observed responses."""
from random import Random
import numpy as np
from mendel.guilds import propose
from .plastic_search import Surface


class Graph:
    def __init__(self,n,degree,seed):
        self.n=n
        self.degree=degree
        self.tie=np.random.default_rng(seed).random((n,n))
        self.distance=np.zeros((n,n))
        self.count=np.zeros((n,n),dtype=int)
        self.edges=np.zeros((n,n),dtype=bool)

    def update(self,ids,signals):
        # The only observations are a panel's opaque IDs and their outputs.
        v=np.asarray(signals).reshape(len(ids),-1)
        if not np.isfinite(v).all() or len(set(ids))!=len(ids):
            raise ValueError("Invalid observations")
        diff=np.mean((v[:,None]-v)**2,axis=-1)
        pair=np.ix_(ids,ids)
        self.count[pair]+=1
        self.distance[pair]+=(diff-self.distance[pair])/self.count[pair]
        before=self.edges.copy()
        for i in ids:
            candidates=np.flatnonzero(self.count[i])
            candidates=candidates[candidates!=i]
            order=np.lexsort((self.tie[i,candidates],self.distance[i,candidates]))
            self.edges[i]=False
            self.edges[i,candidates[order[:self.degree]]]=True
        return dict(grew=np.argwhere(self.edges & ~before).tolist(),
                    pruned=np.argwhere(before & ~self.edges).tolist())

    def save(self):
        return {k:getattr(self,k).tolist() for k in ("distance","count","edges","tie")}

    def restore(self,state):
        for k in ("distance","count","edges","tie"):
            getattr(self,k)[:]=state[k]


class Search(Surface):
    def __init__(self,board):
        super().__init__(board)
        self.ids={p:i for i,p in enumerate(np.ndindex(tuple(board["shape"])))}
        self.links=np.zeros((len(self.ids),len(self.ids)),bool)

    def panel(self,design,seed):
        visited=[(0,0)]
        jitter=Random(seed+10000000)
        def select(free,original,t):
            anchor=min(visited,key=lambda p:sum(design[p][:2]))
            row=self.links[self.ids[anchor]]
            w=[self.aperture[p]*(self.board["gain"] if row[self.ids[p]] else 1.) for p in free]
            pick=original
            if min(w)!=max(w):
                x=(free.index(original)+jitter.random())*sum(w)/len(w)
                for p,size in zip(free,w):
                    x-=size
                    if x<0:
                        pick=p
                        break
            visited.append(pick)
            return pick
        return propose(self.board["explorer"],design,seed,select)
