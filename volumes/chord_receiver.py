"""One-way field relay into a batch of independent fixed Chorus volumes."""
import numpy as np
import torch


class Receiver:
    def __init__(self, board, batch, delay=3, weights=None):
        n = len(board["idx"])
        self.w = torch.zeros(n, n)
        self.w.scatter_(1, torch.as_tensor(board["idx"]), torch.Tensor(board["w"]))
        self.bias = torch.Tensor(board["bias"])
        rng = np.random.default_rng([board["card"]["seed"], 608])
        self.ports = torch.Tensor(rng.standard_normal((3, n)) * .65)
        self.wire = torch.zeros(delay, batch, 3)
        self.x = torch.zeros(batch, n)
        self.output = torch.zeros(batch)
        self.weights = weights

    def step(self, arrows):
        incoming = self.wire[0].clone()
        self.wire = self.wire.roll(-1, 0)
        self.wire[-1] = arrows
        self.x = torch.tanh(.85*(self.x @ self.w.T) + self.bias + incoming @ self.ports)
        if self.weights is not None:
            current = self.x @ self.weights[:-1] + self.weights[-1]
            self.output += .08*(current-self.output)
        return self.output

    def checkpoint(self):
        return tuple(v.clone() for v in (self.x, self.wire, self.output))

    def restore(self, state):
        self.x, self.wire, self.output = (v.clone() for v in state)
