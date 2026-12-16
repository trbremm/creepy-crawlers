"""Two plastic secretory regions feeding the existing motor sheets."""
import numpy as np
from .endurance import Endure


class Glands(Endure):
    def __init__(self, board, seed):
        super().__init__(board, seed)
        xyz = np.asarray(board["volume"]["geometry"]["xyz"])
        # Opposite caps, each a quarter of the inherited tissue.
        poles = np.stack((xyz[:, 2], -xyz[:, 2]))
        self.caps = poles >= np.quantile(poles, .75, axis=1, keepdims=True)
        self.release = self.caps * np.array([[1.], [.17]])
        # Calibrate each receptor once against unit secretion at its own cap.
        self.transport = .8 * self.links
        self.unit = np.linalg.solve(np.eye(len(xyz))-self.transport, .2*self.caps.T).T
        self.fluid = self.unit * np.array([[1.], [.17]])

    def sensitivity(self, cut):
        gains = self.fluid / self.unit
        if cut == "mean":
            return gains.mean(axis=1, keepdims=True)
        if cut in ("fixed", "strain", "interest"):
            for i, label in enumerate(("strain", "interest")):
                if cut in ("fixed", label):
                    gains[i] = (1., .17)[i]
        return gains

    def settle(self, before, immediate, final, after, rested, plastic=True):
        # Recover the cost left after recovery, factoring out the already
        # predicted delivery. No access to world, action, score or phase.
        axis = self.tissue.axis
        x = np.stack((axis @ (before-immediate),
                      axis.sum(axis=1)*(self.boredom-after)))
        felt = axis @ (before-immediate + final-rested)
        error = felt - (self.release*x).sum(axis=0)
        if plastic:
            self.release += .4*self.caps*x*error/(.002+(x*x).sum(axis=0))
            np.clip(self.release, 0., 2., out=self.release)
        self.fluid = self.fluid @ self.transport.T + .2*self.release
