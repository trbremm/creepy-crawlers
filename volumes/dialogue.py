"""Receiver-local plastic readout. No sender, scorer, training labels or damage flags."""
import numpy as np
from .relation_relay import Field

ASK = 2


class Listener:
    def __init__(self, tissue, seed):
        self.tissue = tissue
        rng = np.random.default_rng([seed, 290])
        self.mix = rng.normal(size=(4, 48))
        self.weights = np.zeros((48, 3))

    def cells(self, readings):
        # A missing sensory rail is neutral. All present rails have equal gain.
        x = np.zeros((*readings.shape[:-1], 4))
        x[..., :readings.shape[-1]] = 2.*readings-1
        x[..., 3] = 1
        return np.tanh(x @ self.mix)

    def practice(self, readings, later, exploration, heard, cost):
        """Fit motor returns from a local later sensation, never the source bit."""
        z = self.cells(readings).reshape(-1, 48)
        for action in range(3):
            use = exploration.ravel() == action
            active = z[use]
            # Pay only for later agreement, including actual replies after asking.
            # The first two reply rails have opposite idle polarities.
            reward = ((heard[..., :2] == later[..., None]).mean(-1).ravel()[use]-cost
                      if action == ASK else
                      (later.ravel()[use] == action).astype(float))
            self.weights[:, action] = np.linalg.solve(
                active.T @ active + .001*np.eye(48), active.T @ reward)

    def begin(self, count):
        self.activity = np.full((count, 12), ASK, dtype=np.int8)

    def hear(self, readings):
        winner = (self.cells(readings) @ self.weights).argmax(-1)
        pending = self.activity == ASK
        self.activity[pending] = winner[pending]
        return self.activity == ASK

    def answers(self):
        return [None if ASK in row else Field(self.tissue).receive(row.astype(bool))
                for row in self.activity]

    def save(self, path):
        np.savez(path, tissue=self.tissue, mix=self.mix, weights=self.weights,
                 activity=self.activity)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            obj = cls.__new__(cls)
            for name in ("tissue", "mix", "weights", "activity"):
                setattr(obj, name, data[name])
        return obj
