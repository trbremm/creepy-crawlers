"""Local transmission feedback in the existing stress-gated inspection contact."""
import numpy as np
from .reinforcers import Inspect

ARMS = ("ordinary","unit","low","local","high","uniform")


class Regulate:
    state = ("memory","gain","surprise")
    ask = Inspect.ask

    def __init__(self, gate, arm):
        if arm not in ARMS:
            raise ValueError(arm)
        self.gate,self.arm = gate,arm
        self.axis = gate.tissue.axis
        self.memory = np.zeros_like(gate.tissue.rest)
        self.gain = np.full(len(self.axis),{"low":.8,"high":1.2}.get(arm,1.))
        self.surprise = np.zeros_like(self.gain)

    def modulate(self, rate):
        return rate

    def learn(self, start, end, rested):
        links = self.gate.links
        residual = (self.axis @ rested)**2
        delta = (self.axis @ start)**2-residual
        error = self.axis @ (start-rested)-self.expected
        pulse = delta
        # The second signal propagates the derivative for a common tiny input.
        response = np.ones_like(pulse)
        for _ in range(6):
            pulse = np.tanh(self.gain*(links @ pulse))
            response = (1-pulse**2)*self.gain*(links @ response)
        rate = .06+.30*np.abs(pulse)
        if self.arm=="ordinary":
            rate.fill(.12)
        rate = self.modulate(rate)
        self.memory *= .999
        self.memory[0] += self.key[:,None]*(rate*error)
        trace = dict(rate=rate.tolist(),gain=self.gain.tolist(),response=response.tolist())
        if self.arm not in ("ordinary","unit"):
            self.surprise = .8*self.surprise+.2*np.abs(error)
            # Update only after writing. A weak response opens the next visit.
            adjustment = -.04*np.log(np.maximum(response,1e-9))
            adjustment += .02*(residual-delta+self.surprise)
            self.gain = np.clip(self.gain*np.exp(adjustment),.65,1.45)
            if self.arm=="uniform":
                self.gain.fill(self.gain.mean())
        trace["next_gain"] = self.gain.tolist()
        return trace
