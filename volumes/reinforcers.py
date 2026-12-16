"""A two-motor inspection port. Only the occupied contact receives delayed credit."""
import numpy as np

ARMS = ("ordinary", "fixed", "adaptive", "coupled", "no_progress", "mean")


class Inspect:
    state = ("memory", "fluid", "scale", "persistence", "spread")

    def __init__(self, gate, arm):
        self.gate, self.arm = gate, arm
        self.axis = gate.tissue.axis
        self.memory = np.zeros_like(gate.tissue.rest)
        self.fluid = np.zeros((4,len(self.axis)))
        self.scale = np.ones_like(self.fluid)
        self.persistence = np.full_like(self.fluid,.45)
        self.spread = np.full_like(self.fluid,.5)
        self.sources = gate.caps[[0,1,1,0]]

    def ask(self, touch, needs):
        g = self.gate
        history = g.stationary.copy()
        history[0] = touch
        keys = [g.tissue.key(history,m) for m in g.motors]
        self.drive = self.axis @ needs
        forecasts = np.einsum("pi,kij->pkj",keys,self.memory)
        pressures = forecasts[:,0]*self.drive
        active = g.rng.normal(0,.35,pressures.shape)
        for _ in range(2):
            lateral = active @ g.links.T
            active = np.tanh(pressures+.55*lateral-.4*lateral[::-1])
        request = active.mean(axis=1) @ g.motors
        choice = int(request[0]>0)
        self.key = keys[choice]
        self.expected,self.last_error = forecasts[choice]
        return choice, float(request[0])

    def learn(self, start, end, rested):
        g = self.gate
        change = self.axis @ (start-rested)
        error = change-self.expected
        signals = np.maximum(0.,np.stack((
            self.drive*change,
            -self.drive*error,
            self.last_error-np.abs(error),
            self.drive*(self.axis @ (end-rested)))))
        if self.arm=="no_progress":
            signals[2] = 0.
        if self.arm in ("coupled","no_progress","mean"):
            pain,boredom = g.sensitivity(None)
            # Opposing gland signals attenuate one another locally.
            signals *= np.stack((1/(1+self.fluid[1]),1/(1+self.fluid[0]),
                                 (1+boredom)/(1+pain), (1+pain)/(1+self.fluid[2])))
        if self.arm not in ("ordinary","fixed"):
            # Local adaptation to exposure. Sparse signals linger and spread.
            delta = .08-self.fluid
            self.scale = np.clip(self.scale+.15*delta,.25,3.)
            self.persistence = np.clip(self.persistence+.025*delta,.15,.85)
            self.spread = np.clip(self.spread+.035*delta,.15,.95)
        transported = self.fluid+self.spread*(self.fluid @ g.links.T-self.fluid)
        self.fluid = (self.persistence*transported
                      +(1-self.persistence)*self.sources*self.scale*signals)
        if self.arm=="mean":
            self.fluid[:] = self.fluid.mean(axis=1,keepdims=True)
        rate = .12 if self.arm=="ordinary" else np.clip(.06+self.fluid.sum(axis=0),.06,.55)
        self.memory *= .999
        self.memory[0] += self.key[:,None]*(rate*error)
        self.memory[1] += self.key[:,None]*(.25*(np.abs(error)-self.last_error))
        return self.fluid.mean(axis=1).tolist()
