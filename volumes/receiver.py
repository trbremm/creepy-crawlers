"""Paired tissue, small-displacement receiver. No clock or mode labels at its ports."""
import numpy as np
from .material import Tissue


class Receiver:
    def __init__(self, board, recipe):
        t = Tissue(board)
        pos = t.origin[t.cells]
        i,j = t.i,t.j
        diff = np.eye(len(t.c))[:,t.cells]
        edge = diff[i]-diff[j]
        unit = (t.origin[i]-t.origin[j])/t.original[:,None]
        self.J = (edge[:,:,None]*unit[:,None,:]).reshape(len(i),-1)
        self.dt = recipe["step"]
        self.k = recipe["stiffness"]
        self.yield_fraction = recipe["yield_fraction"]
        self.W = t.base[:,t.cells]+np.diag(np.asarray(t.w["A"])[t.cells])
        self.base = np.asarray(t.w["base"])[t.cells]
        self.alpha = t.alpha
        # The query acts on each site along its radial direction. Use the
        # existing sensory projection to supply the local force magnitude.
        radial = pos.copy()
        radial[:,2] = 0
        radial /= np.linalg.norm(radial,axis=1,keepdims=True)
        self.query = radial*(t.base@np.asarray(t.w["fa"])[:,0])[:,None]
        # Symmetric exchange between neighbouring contact sites.
        lap = edge.T@edge
        np.fill_diagonal(lap,0)
        np.fill_diagonal(lap,-lap.sum(1))
        self.mix = np.eye(len(pos))-lap/np.diag(lap).max()
        self.length = t.original

    def bend(self, shape, probe, *, saturation=0., leak=0., plastic=0.,
             stiffness=1., mirrors=0, rest=None, clamp=False):
        if not (0<=leak<=1 and 0<=plastic<=1 and 0<stiffness<=2 and saturation>=0):
            raise ValueError("Material parameters outside test envelope")
        x = np.asarray(shape,dtype=float).copy()
        if x.shape != (len(probe),16,3) or not np.isfinite(x).all():
            raise ValueError("Expected 16 finite XYZ contact displacements per sample")
        x[:,:,1] *= (-1)**mirrors
        contact = (1-leak)*x+leak*(self.mix@x)
        if saturation:
            contact = saturation*np.tanh(contact/saturation)
        force = (15*contact + .035*np.asarray(probe)[:,None,None]*self.query).reshape(-1,48)
        u = np.zeros_like(force)
        r = np.zeros((len(u),len(self.J))) if rest is None else rest.copy()
        trajectory = []
        for _ in range(6):
            # Linearization of the source spring law about the same cloud.
            strain = u@self.J.T-r
            u += self.dt*(force-self.k*stiffness*(3*u+2*strain@self.J))
            if clamp:
                u.fill(0)
            if plastic:
                excess = np.maximum(0,abs(strain)-.0002*self.length)
                r += plastic*self.yield_fraction*np.sign(strain)*excess
                r = np.clip(r,-.06*self.length,.06*self.length)
            trajectory.append(u.reshape(-1,16,3).copy())
        return np.array(trajectory),r

    def cells(self, trajectory, checkpoint, linear=False):
        # Local strain receptors feed the existing volume's recurrent field.
        g = np.asarray(checkpoint["receptors"])
        state = np.zeros(trajectory.shape[1:3])
        saturated = []
        for displacement in trajectory:
            drive = (displacement*g).sum(2)+state@self.W.T+self.base
            saturated.append(float(np.mean(abs(np.tanh(drive))>.95)))
            state += self.alpha*((drive if linear else np.tanh(drive))-state)
        return state,saturated

    def read(self, trajectory, checkpoint, linear=False):
        state,saturated = self.cells(trajectory,checkpoint,linear)
        return state@checkpoint["head"]+checkpoint["bias"],saturated

    def respond(self, shape, probe, checkpoint, **settings):
        return self.read(self.bend(shape,probe,**settings)[0],checkpoint)[0]

    def sense(self, donor, probe, checkpoint, **settings):
        """One fixed interrogation of a live donor. No elapsed-time channel."""
        contacts = (donor.xyz-donor.origin)[donor.cells]
        return float(self.respond(contacts[None],np.array([probe]),checkpoint,**settings)[0])
