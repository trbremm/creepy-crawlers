"""A plastic projection of local prediction error in an oriented volume."""
import numpy as np
from .composition import Receptive


class Junction:
    def __init__(self,board):
        self.cfg=board["design"]
        self.axis=Receptive(board,"local",self.cfg["width"]).axis
        self.rest=np.zeros((len(self.axis),1+2*self.cfg["order"]))

    def orient(self,history,action):
        drift=complex(*history[0])
        u=complex(*action)
        turn=drift/abs(drift) if self.cfg["frame"]=="surface" and drift else 1+0j
        z=u/abs(u)/turn if u else 0j
        key=[1.]
        for k in range(1,self.cfg["order"]+1):
            key.extend(((z**k).real,(z**k).imag))
        return turn,np.asarray(key)

    def predict(self,h,u):
        turn,key=self.orient(h,u)
        field=self.rest@key
        v=complex(*(field@self.axis*2/len(field)))*turn
        return np.array([v.real,v.imag])

    def experience(self,h,u,innovation):
        if self.cfg["frame"]=="none":
            return
        turn,key=self.orient(h,u)
        delta=complex(*(innovation-self.predict(h,u)))/turn
        pressure=self.axis@[delta.real,delta.imag]
        self.rest+=.75*pressure[:,None]*key/(key@key)
