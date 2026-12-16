"""Transient loads share the oriented contacts with permanent deformation."""
import numpy as np
from .horizon_surprise import Explorer


class Consolidator(Explorer):
    def __init__(self,board,count,rest,mode):
        super().__init__(board,count,rest)
        if mode not in ("frozen","immediate","elastic","repeat","confirm"):
            raise ValueError(mode)
        self.mode = mode
        self.rule = board["consolidation"]
        self.pending = {}
        self.elastic = np.zeros_like(self.rest)

    def state(self):
        return dict(rest=self.rest.tolist(),pending=[
            [list(key),age,base.tolist(),value]
            for key,(age,base,value) in self.pending.items()])

    def restore(self,state):
        self.rest[:] = state["rest"]
        self.pending = {tuple(key):(age,np.asarray(base),value)
                        for key,age,base,value in state["pending"]}
        self.rebuild()

    def rebuild(self):
        # Sparse pressure records regenerate the temporary 1024 x 48 contact
        # fields, including the opposite normals. No stored outcome is read out.
        self.elastic.fill(0)
        for (i,j,face,c),(_,base,value) in self.pending.items():
            h,u = self.cue(i,base,j)
            pressure = self.axis[:,c]*value*self.s["yield_rate"]/2
            field = self.key(h,u)[:,None]*pressure
            self.elastic[0] += field
            self.elastic[1] += self.s["normals"][face]*field

    def advance(self,steps=1):
        fade = 2**(-steps/self.rule["half_life"])
        self.pending = {key:(a+steps,b,v*fade) for key,(a,b,v) in self.pending.items()
                        if a+steps<=self.rule["lifetime"]}
        self.rebuild()

    def predict(self,i,base,j):
        h,u = self.cue(i,base,j)
        return base+self.recall(h,u,material=self.rest+self.elastic)

    def observe(self,i,base,j,side,actual):
        # Compare to rest so a second surprise is not hidden by temporary relief.
        residual = actual-(base+self.imagine(i,base,j))[side]
        if self.mode=="frozen":
            return []
        if self.mode=="immediate":
            self.correct(i,base,j,side,residual)
            return []
        events = []
        for c,x in enumerate(residual.tolist()):
            key = i,j,side,c
            age,origin,old = self.pending.pop(key,(None,None,0.))
            agree = old*x>0
            transfer = 0.
            if old and x and (self.mode=="repeat" or (self.mode=="confirm" and agree)):
                transfer = float(np.copysign(min(abs(old),abs(x)),old))
                self.correct(i,origin,j,side,np.eye(2)[c]*transfer)
            elif x:
                self.pending[key] = (0,base.copy(),x)
            events.append(dict(component=c,age=age,old=old,new=x,
                               agreed=agree,transfer=transfer))
        self.rebuild()
        return events
