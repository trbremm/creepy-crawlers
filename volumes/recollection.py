"""A second sheet senses both writing and recalling. Only the incident face updates."""
import numpy as np
from .oriented import Tissue
from .stem_echo import Echo


class Observer:
    def __init__(self,board):
        self.sheet=Tissue(board)
        self.normals=board["observer"]["normals"]

    def receive(self,cue,vector,normal):
        t=self.sheet
        k=t.key(cue["history"],cue["action"])
        t.rest*=t.s["retention"]
        even,odd=np.einsum("i,kij->kj",k,t.rest)
        residual=t.axis@vector-(even+normal*odd)
        t.active[0]=k[:,None]*residual/2
        t.active[1]=normal*t.active[0]
        t.rest+=t.s["yield_rate"]*t.active

    def inspect(self,cue,sign=1):
        return self.sheet.recall(cue["history"],cue["action"],sign)


class Recollection:
    def __init__(self,board):
        self.source=Echo(board)
        self.observer=Observer(board)

    def experience(self,event):
        self.source.write(event,event["faces"])
        vector=np.subtract(*event["faces"])*self.source.tissue.s["gain"]/2
        self.observer.receive(event,vector,self.observer.normals[0])
        return vector

    def recall(self,cue):
        vector=self.source.read(cue)
        self.observer.receive(cue,vector,self.observer.normals[1])
        return vector
