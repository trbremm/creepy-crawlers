"""Path-dependent contact geometry. Only orientation and normal are stored."""
import numpy as np
from .deformation import norm


class Fibre:
    def __init__(self, geometry, scale=.001):
        if not 0<scale<1:
            raise ValueError("Invalid tilt scale")
        self.g,self.scale = geometry,scale
        self.normal = np.zeros((len(geometry.i),3))
        self.normal[:,2] = 1
        self.tangent = np.zeros_like(self.normal)
        self.tangent[:,0] = 1
        self.zero = geometry.angle(geometry.x)

    def visit(self, displacement):
        g = self.g
        x = g.x+displacement
        length = norm(x[g.j]-x[g.i])
        tilt = g.length*(g.angle(x)-self.zero)
        self.turn(np.stack((length-g.length,tilt,np.full_like(length,self.scale)),1))

    def turn(self, normals):
        # Shortest rotation between adjacent socket normals. The tangent
        # follows that rotation without additional spin about the normal.
        b = normals/norm(normals)[:,None]
        axis = np.cross(self.normal,b)
        denom = 1+(self.normal*b).sum(1)
        if not np.all(denom>1e-10):
            raise ValueError("Ambiguous transport across antipodes")
        v = np.cross(axis,self.tangent)
        y = self.tangent+v+np.cross(axis,v)/denom[:,None]
        y -= b*np.sum(b*y,axis=1)[:,None]
        self.tangent = y/norm(y)[:,None]
        self.normal = b

    def close(self):
        self.visit(np.zeros_like(self.g.x))
        return self.tangent[:,0]+1j*self.tangent[:,1]

    def snapshot(self):
        return dict(normal=self.normal.tolist(),tangent=self.tangent.tolist(),scale=self.scale)

    @classmethod
    def resume(cls,geometry,state):
        obj = cls(geometry,state["scale"])
        a,b = (np.array(state[k],float) for k in ("normal","tangent"))
        if (a.shape!=obj.normal.shape or b.shape!=a.shape or not np.allclose(norm(a),1)
                or not np.allclose(norm(b),1) or not np.allclose(np.sum(a*b,1),0)):
            raise ValueError("Invalid socket frame")
        obj.normal,obj.tangent = a,b
        return obj


def carry(g,frames,scale=.001):
    layer = Fibre(g,scale)
    for x in frames:
        layer.visit(x)
    return layer.close()


def increments(g,frames,scale=.001,one_axis=False,close=True):
    """Local rotations in observation order, optionally returning to zero."""
    if not 0<scale<1:
        raise ValueError("Invalid scale")
    x = g.x+np.asarray(frames)
    extension = norm(x[:,g.j]-x[:,g.i])-g.length
    bend = g.length*(g.angle(x)-g.angle(g.x))
    coords = np.stack((extension,bend,np.zeros_like(bend)),axis=2)/scale
    if one_axis:
        coords[:,:,0] += coords[:,:,1]
        coords[:,:,1] = 0
    eye = np.eye(3)
    if close:
        coords = np.concatenate((coords,np.zeros_like(coords[:1])))
    for w in np.diff(coords,axis=0,prepend=0.):
        a = norm(w)[:,None,None]
        cross = np.cross(eye,w[:,None,:])
        rot = eye+np.sinc(a/np.pi)*cross+.5*np.sinc(a/(2*np.pi))**2*(cross@cross)
        yield rot


def roll_frame(g,frames,scale=.001,one_axis=False):
    """Free contact rolls about two axes as its local triangle changes."""
    frame = np.tile(np.eye(3),(len(g.i),1,1))
    for rot in increments(g,frames,scale,one_axis):
        frame = rot@frame
    return frame
