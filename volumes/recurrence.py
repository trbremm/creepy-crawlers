"""Regulated inspection with delayed contact traces and optional phase windows."""
import numpy as np
from .regulation import Regulate

ARMS = ("plain","space","time","combined","scrambled")
DELAY = 3


class Recurrence(Regulate):
    state = Regulate.state+("phases","pending","predictions","count")

    def __init__(self, gate, arm):
        super().__init__(gate,"local")
        if arm not in ARMS:
            raise ValueError(arm)
        self.mode = arm
        self.theta = np.arctan2(self.axis[:,1],self.axis[:,0])
        self.phases = np.zeros(2)
        self.count = np.zeros(1,dtype=int)
        self.pending = np.zeros((DELAY,len(self.memory[0])))
        self.predictions = np.zeros((DELAY,len(self.axis)))

    def sense(self, pads):
        self.pads = pads

    def ask(self, touch, needs):
        # The second analogue contact shares the inherited sensory address.
        saved = self.gate.stationary[1].copy()
        self.gate.stationary[1] = self.pads
        try:
            return super().ask(touch,needs)
        finally:
            self.gate.stationary[1] = saved

    def modulate(self, rate):
        # Difference component of two spatial orders (2,3) and two clocks.
        space = self.theta if self.mode in ("space","combined","scrambled") else 0.
        beat = self.phases[1]-self.phases[0] if self.mode in ("time","combined","scrambled") else 0.
        if self.mode=="scrambled":
            # Independent of the gate noise, the task and the outcome.
            beat += np.random.default_rng(int(self.count[0])+5812).uniform(-np.pi,np.pi)
        self.window = np.ones_like(rate)
        if self.mode!="plain":
            self.window += .65*np.cos(space+beat)
        return rate*self.window

    def advance(self, outcome):
        # Store only the chosen contact and its expectation. The simulator
        # delivers the corresponding recovery three visits later.
        slot = int(self.count[0])%DELAY
        key,pred = self.key,self.expected
        trace = None
        if outcome is not None:
            self.key,self.expected = self.pending[slot],self.predictions[slot]
            start,rested = outcome
            trace = super().learn(start,None,rested)
            trace = dict(rate=trace["rate"],window=self.window.tolist(),
                         phase=self.phases.tolist())
        self.pending[slot] = key
        self.predictions[slot] = pred
        # Clock speeds respond to the existing strain gain and forecast errors.
        self.phases += (.51+.04*self.gate.sensitivity(None)[0].mean(),
                        .64+.12*self.surprise.mean())
        self.phases %= 2*np.pi
        self.count[0] += 1
        return trace
