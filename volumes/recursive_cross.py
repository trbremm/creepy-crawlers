"""Recurrent crossing with a full grid carried beside the observed graph."""
import numpy as np
from .crossing import sources
from .neighbours import Graph


def unit(grid):
    mass=grid.sum()
    return grid/mass if mass else grid


def cross(a,b):
    # Both orientations, without projecting the previous sheet to a single address.
    return np.outer(a.sum(1),b.sum(0))+np.outer(b.sum(1),a.sum(0))


class Thought:
    def __init__(self,board,graph,prefix,grades,mode):
        self.shape=tuple(board["shape"])
        self.share=board["share"]
        self.mode=mode
        self.path=list(prefix)
        self.grades=dict(zip(prefix,grades,strict=True))
        self.graph=Graph(int(np.prod(self.shape)),board["degree"],0)
        self.graph.restore(graph)
        self.current=self.shallow=None
        self.depth=0

    def save(self):
        return dict(path=self.path.copy(),grades=list(self.grades.values()),graph=self.graph.save(),
                    current=None if self.current is None else self.current.tolist(),
                    shallow=None if self.shallow is None else self.shallow.tolist(),depth=self.depth)

    def restore(self,state):
        self.path=state["path"].copy()
        self.grades=dict(zip(self.path,state["grades"],strict=True))
        self.graph.restore(state["graph"])
        for attr in ("current","shallow"):
            v=state[attr]
            setattr(self,attr,None if v is None else np.array(v))
        self.depth=state["depth"]

    def propose(self,order,permutation):
        links=self.graph.edges
        free=np.ones(len(links),bool)
        free[self.path]=False
        if len(self.path)==5:
            a,b=sources(self.path,self.grades,links)
        else:
            a=self.path[-1]
            others=sorted(self.path[:-1],key=self.grades.__getitem__)
            b=next((x for x in others if not (links[a,x] or links[x,a]) and links[x].any()),None)
        ok=free & ~links[a]
        if b is not None:
            ok &= ~links[b]
        eligible=order[ok[order]]
        fallback=int(eligible[0] if len(eligible) else order[free[order]][0])
        left=unit(links[a].reshape(self.shape).astype(float))
        right=unit(links[b].reshape(self.shape).astype(float)) if b is not None else np.zeros(self.shape)
        def field(memory):
            parent=left if memory is None else (1-self.share)*left+self.share*memory
            return cross(parent,right)
        def pick(grid):
            if len(eligible):
                values=grid.ravel()[eligible]
                if values.max()>0:
                    return int(eligible[values.argmax()]),True
            return fallback,False
        plain=field(None)
        memory=self.current
        if self.mode=="shuffle" and memory is not None:
            memory=memory.ravel()[permutation].reshape(self.shape)
        if self.mode=="one":
            memory=self.shallow
        if self.mode=="forget":
            memory=None
        grid=plain if memory is None else field(memory)
        p,hit=pick(grid)
        if self.mode=="uniform":
            p,hit=int(order[free[order]][0]),False
        cut=pick(plain)[0]
        short=pick(field(self.shallow))[0] if self.mode=="recursive" else p
        depth=0 if not hit else 1 if memory is None else self.depth+1
        info=dict(a=a,b=b,p=p,hit=hit,depth=depth,cut=cut,short=short,
                  novel=bool(self.graph.count[p,p]==0),mass=float(grid.sum()))
        return info,grid,plain

    def experience(self,proposal,grade,signals):
        info,grid,plain=proposal
        p=info["p"]
        assert p not in self.grades
        self.path.append(p)
        self.grades[p]=grade
        # Co-observe the new response with earlier tested ones once per pair.
        v=np.asarray(signals).reshape(len(self.path),-1)
        g=self.graph
        prev=self.path[:-1]
        diff=np.mean((v[:-1]-v[-1])**2,axis=1)
        g.count[p,p]+=1
        g.count[p,prev]+=1
        g.count[prev,p]=g.count[p,prev]
        g.distance[p,prev]+=(diff-g.distance[p,prev])/g.count[p,prev]
        g.distance[prev,p]=g.distance[p,prev]
        ids=np.asarray(self.path)
        cost=np.where(g.count[ids]>0,g.distance[ids],np.inf)
        cost[np.arange(len(ids)),ids]=np.inf
        near=np.lexsort((g.tie[ids],cost),axis=1)[:,:g.degree]
        # An initial site can have fewer than three previous co-observations.
        g.edges[ids]=False
        g.edges[ids[:,None],near]=g.count[ids[:,None],near]>0
        self.current=unit(grid) if info["hit"] and self.mode in ("recursive","shuffle") else None
        self.shallow=unit(plain) if info["hit"] and plain.sum() else None
        self.depth=info["depth"]
