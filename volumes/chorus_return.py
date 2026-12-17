"""Local contact feedback for the flat Chorus board. No access to targets or readers."""
import numpy as np
from volumes.chorus_outer import sensitivity


class Boundary:
    def __init__(self, board, ports, load):
        self.board = board
        self.ports = ports
        self.load = load.copy()
        self.x = np.zeros(len(board["idx"]))
        self.pressure = np.zeros_like(self.x)

    def checkpoint(self):
        return dict(x=self.x.tolist(), pressure=self.pressure.tolist(), load=self.load.tolist())

    def restore(self, state):
        for name in ("x", "pressure", "load"):
            getattr(self, name)[:] = state[name]

    def step(self, sample, noise, arm="live", tape=None):
        """One physical sample and exogenous noise vector. Tape replaces |x[t-1]|."""
        if arm not in ("live", "input", "frozen", "tape"):
            raise ValueError(arm)
        if arm != "frozen":
            self.load += -np.expm1(-1/256) * (np.abs(sample) - self.load)
        if arm in ("live", "tape"):
            source = np.abs(self.x) if arm == "live" else tape
            self.pressure += -np.expm1(-1/16) * (source - self.pressure)
            load = self.load[:, None] + self.pressure
        else:
            load = self.load[:, None]
        gain = sensitivity(load)
        drive = sample @ (self.ports * gain)
        b = self.board
        recurrent = (b["w"] * self.x[b["idx"]]).sum(1)
        self.x = np.tanh(1.5 * recurrent + (b["bias"] + drive + noise))
        return gain, drive
