"""One graph, several distinct meanings of a change of shape."""
import numpy as np


def norm(v):
    return np.linalg.norm(v,axis=-1)


class Geometry:
    def __init__(self,tissue,seam):
        self.t,self.s = tissue,seam
        self.x = tissue.origin[tissue.cells]
        self.i,self.j = seam.i,seam.j
        self.b = self.x[self.j]-self.x[self.i]
        self.length = norm(self.b)
        self.unit = self.b/self.length[:,None]
        # Third point local to the same contact. Choose by rest distances.
        d = norm(self.x[:,None]-self.x)
        np.fill_diagonal(d,np.inf)
        self.k = np.argmin(d[self.i]+d[self.j],axis=1)

    def kernel(self,x,axis):
        # The interior-to-interior part of the shelf radial kernel, both directions.
        g = self.t.g
        v = x[...,self.j,:]-x[...,self.i,:]
        d = np.sqrt(norm(v)**2+1e-9)
        axial = v@axis/d
        radial = np.maximum(0,1-(d/g["reach"])**2)[...,None]**2
        radial = radial*np.exp(-((d[...,None]-g["centres"])/g["width"])**2)
        b,a = (np.array(g[k])[self.t.cells] for k in ("B","G"))
        return np.stack([(radial*(b[index]+sign*axial[...,None]*a[index])).sum(-1)
                         for index,sign in ((self.i,1),(self.j,-1))],axis=-1)

    def angle(self,x):
        a = x[...,self.j,:]-x[...,self.i,:]
        b = x[...,self.k,:]-x[...,self.i,:]
        return (a*b).sum(-1)/(norm(a)*norm(b))

    def measures(self,shapes,axis=(0.,0.,1.)):
        x = self.x+shapes
        relative = shapes[...,self.j,:]-shapes[...,self.i,:]
        longitudinal = (relative*self.unit).sum(-1)
        return dict(relative=norm(relative),
                    length=abs(norm(self.b+relative)-self.length),
                    slide=norm(relative-longitudinal[...,None]*self.unit),
                    hinge=abs(self.angle(x)-self.angle(self.x))*self.length,
                    kernel=norm(self.kernel(x,axis)-self.kernel(self.x,[0.,0.,1.])))

    def cycle(self,shapes):
        # Close through zero. A directed area changes sign under reversal.
        v = shapes[:,self.j]-shapes[:,self.i]
        return np.cross(v[:-1],v[1:]).sum(0)/2


def match_budget(damage,budget):
    """Evaluator only. One common scale factor to equalize total exchange."""
    if not 0<budget<1 or np.any(damage<0):
        raise ValueError("Invalid budget")
    if np.max(damage)<1e-22:
        return np.full_like(damage,budget)
    a = damage/np.max(damage)
    lo,hi = 0.,1e12
    for _ in range(90):
        m = (lo+hi)/2
        if np.mean(1/(1+m*a))>budget:
            lo=m
        else:
            hi=m
    return 1/(1+hi*a)
