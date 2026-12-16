"""Passive interfaces written by relative motion. No teacher or task inputs."""
import numpy as np


class Seam:
    def __init__(self, mix, scale=.001, rate=.025):
        mix = np.asarray(mix,float)
        if (mix.ndim!=2 or len(mix)!=mix.shape[1] or not np.allclose(mix,mix.T)
                or np.min(mix)<0 or not np.allclose(mix.sum(1),1)
                or not 0<rate<=1 or not 0<scale<1):
            raise ValueError("Invalid mixing geometry or material constants")
        self.n = len(mix)
        self.i,self.j = np.nonzero(np.triu(mix,1))
        self.w = mix[self.i,self.j]
        self.scale,self.rate = scale,rate
        self.fabric = np.zeros((len(self.i),3,3))

    def write(self, shape):
        x = np.asarray(shape,float)
        if x.shape != (self.n,3) or not np.isfinite(x).all():
            raise ValueError("One displacement per material point required")
        d = (x[self.i]-x[self.j])/self.scale
        target = d[:,:,None]*d[:,None,:]
        self.fabric += self.rate*(target-self.fabric)

    def passage(self, directional=False):
        if directional:
            return np.linalg.inv(np.eye(3)+self.fabric)
        return 1/(1+np.trace(self.fabric,axis1=1,axis2=2))

    def transmit(self, shapes, conductance=None):
        x = np.asarray(shapes,float)
        if x.shape[-2:]!=(self.n,3):
            raise ValueError("Wrong material shape")
        c = self.passage() if conductance is None else np.asarray(conductance)
        diff = x[...,self.j,:]-x[...,self.i,:]
        if c.shape==(len(self.i),):
            flux = diff*c[:,None]
        elif c.shape==self.fabric.shape:
            flux = np.einsum("eij,...ej->...ei",c,diff)
        else:
            raise ValueError("Unknown interface")
        y = x.copy()
        for edge,(i,j) in enumerate(zip(self.i,self.j)):
            f = self.w[edge]*flux[...,edge,:]
            y[...,i,:] += f
            y[...,j,:] -= f
        return y
