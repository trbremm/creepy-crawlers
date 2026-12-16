"""Short offline interventions on a live Recurrence inspection memory."""
import numpy as np
from .recurrence import Recurrence

QUIET = ("rest","replay","tune","full","prune","random_full","mispaired")


class Sleeper(Recurrence):
    def __init__(self, gate, law):
        super().__init__(gate,"time")
        self.law = law
        self.rows = np.arange(len(self.memory[0]))
        self.tick = 0

    def begin(self, arm):
        if arm not in QUIET:
            raise ValueError(arm)
        self.arm = arm
        source = self.memory[0]
        if arm in ("full","random_full","replay","mispaired"):
            # Each site's own deformation excites the other sites through
            # their shared contacts. Store only the transient rehearsal pairs.
            patterns = source.T / np.maximum(np.linalg.norm(source,axis=0)[:,None],1e-12)
            self.targets = patterns @ source
            if arm=="mispaired":
                self.targets = np.roll(self.targets,1,axis=0)
        if arm not in ("rest","replay"):
            self.rows = self.select(source,arm)
            self.memory = self.memory[:,self.rows].copy()
            if arm!="prune":
                scale = np.linalg.norm(source,axis=0)
                self.memory[0] *= scale/np.maximum(np.linalg.norm(self.memory[0],axis=0),1e-12)
        if hasattr(self,"targets"):
            self.patterns = patterns[:,self.rows].copy()

    def select(self,source,arm):
        power = np.sum(source**2,axis=1)
        if arm=="random_full":
            power = np.random.default_rng(887).random(len(power))
        return np.sort(np.argsort(power,kind="stable")[-self.law["keep"]:])

    def step(self):
        if self.tick>=self.law["steps"]:
            raise ValueError("Interval complete")
        self.memory *= self.law["retention"]
        if hasattr(self,"targets"):
            x = self.patterns[self.tick]
            residual = self.targets[self.tick]-x @ self.memory[0]
            self.memory[0] += self.law["rehearsal"]*np.outer(x,residual)/max(x@x,1e-12)
        self.tick += 1
        if self.tick==self.law["steps"] and hasattr(self,"targets"):
            del self.patterns, self.targets

    def finish(self):
        if self.tick!=self.law["steps"]:
            raise ValueError("Incomplete interval")
        # Preserve the sensory basis. Only the memory connections shrink.
        tissue = self.gate.tissue
        key = tissue.key
        rows = self.rows.copy()
        tissue.key = lambda history,action: key(history,action)[rows]
        self.pending = self.pending[:,rows]
        self.memory = np.ascontiguousarray(self.memory)
