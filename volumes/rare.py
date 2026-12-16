"""Learn the sensorimotor effect of recall failures on a shared tactile surface."""
import numpy as np
from .sleep import Sleeper


class Learner(Sleeper):
    def __init__(self,board,seed,rule):
        super().__init__(board,seed,"adaptive")
        self.rule = rule
        self.cfg = board["omission"]
        self.centres = .135*self.tissue.axis[:,1]
        # Independent running estimates of felt effort with / without recall.
        self.exposure = np.zeros((2,len(self.centres)))
        self.mask_rng = np.random.default_rng(seed+83)

    def approach(self,texture,strain,probe=False):
        t = self.tissue
        self.stationary[0] = texture
        self.known = any(np.any(t.key(self.stationary,m)>t.cfg["match"]) for m in self.motors)
        self.blocked = False if probe else bool(self.mask_rng.integers(2)) and self.known
        self.stim = np.exp(-.5*((texture[1]-self.centres)/self.cfg["width"])**2)
        self.drive = t.axis @ strain
        if self.blocked:
            return self.intend(strain,0.,cut="memory")
        return super().approach(texture,strain)

    def contact(self,direction,push):
        t = self.tissue
        # Both outcomes are experienced on different visits. No access to
        # unchosen movements, terrain generation or the evaluator's score.
        if self.known:
            row = self.exposure[int(self.blocked)]
            work = (t.axis @ push)*self.drive
            row += self.cfg["step"]*self.stim*(work-row)
        signal = self.exposure[1]-self.exposure[0]
        self.saving = float(self.stim@signal/max(self.stim.sum(),1e-12))
        motor = self.motors[int(direction>0)]
        t.update(self.stationary,motor,push)
        j = int(t.key(self.stationary,motor).argmax())
        if self.rule=="predict":
            return
        if self.rule=="size":
            credit = float(np.linalg.norm(push))/.55
        else:
            credit = self.saving/self.cfg["threshold"]
            if self.rule=="reverse":
                credit = -credit
        t.credit[j] = .09*np.clip(credit,-1.,1.)
