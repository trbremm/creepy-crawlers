"""Passive two-volume transducer. Keep learned contact geometry between calls."""
import numpy as np
from .deformation import Geometry
from .insulation import Seam
from .transport import Fibre, roll_frame


class PlasticPort:
    def __init__(self,donor,receiver,scale=.001):
        self.receiver = receiver
        self.layer = Seam(receiver.mix,scale)
        self.geometry = Geometry(donor,self.layer)
        self.fibre = Fibre(self.geometry,scale)
        self.frame = np.tile(np.eye(3),(len(self.layer.i),1,1))
        self.left = self.frame.copy()
        self.right = self.frame.copy()
        self.moment = np.zeros_like(self.geometry.x)

    def visit(self,x):
        self.layer.write(x)
        self.fibre.visit(x)
        # Incremental roll from previous x to x. The initial and final
        # legs via the origin cancel between successive calls.
        g = self.geometry
        a = roll_frame(g,[self.moment,x],self.layer.scale)
        # frame stores the state as if returned to zero after each visit.
        self.frame = a@self.frame
        self.moment = np.array(x,copy=True)

    def rest(self):
        self.visit(np.zeros_like(self.geometry.x))
        self.compose(self.frame)
        self.frame[:] = np.eye(3)

    def compose(self,turn):
        """Same completed excursion acts in world and local frames."""
        self.left = turn@self.left
        self.right = self.right@turn

    def contact(self,kind="turn",digits=None):
        s = self.layer
        if kind=="turn":
            force = self.fibre.tangent.copy()
        elif kind=="roll":
            force = (self.frame@self.left)[:,:,0].copy()
        elif kind=="opposed":
            force = (self.left-self.right)[:,:,0]
        elif kind=="gate":
            force = np.zeros_like(self.fibre.tangent)
            force[:,0] = self.fibre.tangent[:,0]**2
        else:
            raise ValueError("Unknown socket")
        if kind!="opposed":
            force[:,0] -= 1
        if digits is not None:
            force = np.round(force,digits)
        result = np.zeros_like(self.geometry.x)
        for side in (s.i,s.j):
            np.add.at(result,side,force*s.w[:,None])
        return .01*result

    def snapshot(self):
        return dict(fibre=self.fibre.snapshot(),frame=self.frame.tolist(),
                    left=self.left.tolist(),right=self.right.tolist(),
                    moment=self.moment.tolist(),fabric=self.layer.fabric.tolist())

    def restore(self,state):
        f = Fibre.resume(self.geometry,state["fibre"])
        a,b,c = (np.array(state[k],float) for k in ("frame","moment","fabric"))
        if (f.scale!=self.layer.scale or a.shape!=self.frame.shape or b.shape!=self.moment.shape
                or c.shape!=self.layer.fabric.shape or not np.isfinite(b).all()
                or not np.allclose(a@a.transpose(0,2,1),np.eye(3))
                or not np.allclose(np.linalg.det(a),1)
                or not np.allclose(c,c.transpose(0,2,1)) or np.min(np.linalg.eigvalsh(c))<-1e-10):
            raise ValueError("Invalid material checkpoint")
        left,right = [np.array(state[k],float) for k in ("left","right")]
        for r in (left,right):
            if (r.shape!=a.shape or not np.allclose(r@r.transpose(0,2,1),np.eye(3))
                    or not np.allclose(np.linalg.det(r),1)):
                raise ValueError("Invalid accumulated frame")
        self.fibre,self.frame,self.moment,self.layer.fabric = f,a,b,c
        self.left,self.right = left,right

    def pass_shape(self,x):
        return self.layer.transmit(x)
