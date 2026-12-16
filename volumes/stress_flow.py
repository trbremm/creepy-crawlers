"""Immediate bodily stress changes gate plasticity at the last inspection contact."""
import numpy as np
from .reinforcers import Inspect

GAINS = {"fade":.8,"unit":1.,"amplify":1.2,"mean":1.}
ARMS = ("ordinary","direct",*GAINS)


class Stress:
    state = ("memory",)
    # Keep the existing motor competition and key, without any secretory state.
    ask = Inspect.ask

    def __init__(self, gate, arm):
        if arm not in ARMS:
            raise ValueError(arm)
        self.gate,self.arm = gate,arm
        self.axis = gate.tissue.axis
        self.memory = np.zeros_like(gate.tissue.rest)

    def learn(self, start, end, rested):
        delta = (self.axis @ start)**2 - (self.axis @ rested)**2
        pulse = delta
        if self.arm in GAINS:
            for _ in range(6):
                pulse = np.tanh(GAINS[self.arm]*(self.gate.links @ pulse))
        rate = .06+.30*np.abs(pulse)
        if self.arm=="ordinary":
            rate.fill(.12)
        elif self.arm=="mean":
            rate.fill(rate.mean())
        error = self.axis @ (start-rested)-self.expected
        self.memory *= .999
        self.memory[0] += self.key[:,None]*(rate*error)
        return rate.tolist()
