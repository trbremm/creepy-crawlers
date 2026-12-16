"""Fast pressure receptor alongside the longer learned motor prediction."""
import numpy as np
from .clown_depth import Look


def sample(x, y, phase, mode):
    """Default coarse carrier of resonant-volume/field.js, on the actual T1 sites."""
    tau = 2*np.pi
    angle = tau*9/360
    u, v = 12*(np.cos(angle)-1), 12*np.sin(angle)

    def ring(a):
        return np.cos(tau*(1.8*np.hypot(a-.13, y+.09)+phase))

    def grid(a):
        return .5*(np.cos(tau*(u*a+v*y))+np.cos(tau*(u*y-v*a)))

    if mode == "RG":
        r = ring(x)
        return r*grid(x+.18*r)
    if mode == "GR":
        g = grid(x)
        return g*ring(x+.18*g)
    raise ValueError(mode)


class Alarm(Look):
    def __init__(self, board, seed, mode):
        super().__init__(board, seed)
        self.mode = mode
        self.xy = np.asarray(board["volume"]["geometry"]["xyz"])[:, :2].T
        self.state = np.zeros(len(self.xy[0]))
        self.touching = False

    def pressure(self, pads, needs, cut=None):
        left, right = pads
        if left+right > 0:
            self.touching = True
            if self.mode == "plain":
                load = self.tissue.axis @ pads
            else:
                load = (left+right)*sample(*self.xy, (left-right)*.2, self.mode)
            self.state = (.0 if cut=="trace" else .55)*self.state + load
            return None
        if not self.touching:
            return None
        self.touching = False
        # The release is the one decision opportunity in a pressure episode.
        # All arms get the same twelve readouts, energy and controller.
        cue = self.state.reshape(12,4).mean(axis=1)
        self.address = .055*cue.reshape(6,2)/max(1e-12, np.linalg.norm(cue))
        self.state.fill(0)
        choice = self.choose(needs, cut)
        return dict(interrupt=choice["depth"], activity=choice["field"],
                    address=self.address.ravel().tolist())

    def cue(self, needs):
        return self.address
