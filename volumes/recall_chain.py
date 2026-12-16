"""Replace self-return with a one-step plastic junction between retrievals."""
import numpy as np
from .reciprocal import Loop


class Chain(Loop):
    def __init__(self,board):
        super().__init__(board)
        self.spec=board["chain"]
        self.can_rehearse=board.get("self_rehearsal")=="generated-contact-field"
        n=self.source.tissue.s["contacts"]
        width=len(range(0,n,self.spec["stride"]))
        self.links=np.zeros((n,dict(content=2,contacts=width,joint=2*width)[self.spec["port"]]))
        self.trace=np.zeros(self.links.shape[1])

    def unit(self,x):
        return x/np.hypot(self.spec["floor"],np.linalg.norm(x))

    def pattern(self,key,vector):
        a=self.unit(key[::self.spec["stride"]])
        b=self.unit(vector)
        if self.spec["port"]=="contacts":return a
        if self.spec["port"]=="content":return b
        return np.outer(a,b).ravel()

    def rehearse(self,cue):
        sheet=self.source.tissue
        key=sheet.key(cue["history"],cue["action"])
        v=self.recall(cue)
        self.associate(self.trace,key)
        self.trace=self.pattern(key,v)

    def associate(self,trace,key):
        residual=key-np.einsum("ij,j->i",self.links,trace)
        self.links+=self.spec["rate"]*np.outer(residual,trace)

    def start(self,cue):
        t=self.source.tissue
        key=t.key(cue["history"],cue["action"])
        self.trace=self.pattern(key,self.source.read(cue))

    def advance(self,learn=False):
        raw=np.einsum("ij,j->i",self.links,self.trace)
        self.raw_strength=float(np.linalg.norm(raw))
        key=self.unit(raw)
        s=self.source.tissue
        odd=np.einsum("i,ij->j",key,s.rest[1])
        vector=odd@s.axis*(2*s.s["gain"]/len(odd))
        if learn:
            if not self.can_rehearse:raise ValueError("Missing self-rehearsal join")
            self.associate(self.trace,key)
        self.trace=self.pattern(key,vector)
        return key,vector
