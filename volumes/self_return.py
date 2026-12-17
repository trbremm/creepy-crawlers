"""An unlabeled receiver with a plastic signed return to each site."""
import numpy as np
import torch


class SelfReturn:
    def __init__(self, board, batch, seed, lag=16, plastic=True, regulate=False):
        n = len(board["idx"])
        self.w = torch.zeros(n, n)
        self.w.scatter_(1, torch.as_tensor(board["idx"]), torch.Tensor(board["w"]))
        self.bias = torch.Tensor(board["bias"])
        self.regulate = regulate
        self.offset = torch.zeros(batch, n)
        self.rest = torch.zeros(batch)
        rng = np.random.default_rng([seed, 1541])
        self.ports = torch.Tensor(rng.standard_normal((32, n))/np.sqrt(32))
        self.terminal = torch.nn.functional.normalize(
            torch.Tensor(rng.standard_normal((1, n)))).repeat(batch, 1)
        self.gain = torch.Tensor(rng.uniform(-.25, .25, (1, n))).repeat(batch, 1)
        self.lag = lag
        self.plastic = plastic
        self.x = torch.zeros(batch, n)
        self.level = torch.zeros(batch)
        self.line = torch.zeros(max(1, lag), batch, n)
        self.head = 0

    def step(self, raw, learn=False, redirect=None):
        """One tick. The optional redirect is a wiring lesion used only in tests."""
        past = self.line[self.head]
        if redirect is not None:
            past = past[redirect]
        current = raw @ self.ports + .85*(self.x @ self.w.T) + self.bias
        if self.lag:
            current += self.gain*past
        self.x = torch.tanh(current+self.offset)
        post = (self.x*self.terminal).sum(-1)+self.rest
        self.level += .08*(post-self.level)
        if learn:
            if self.regulate:
                self.offset -= .02*self.x
                self.rest -= .02*post
            # Local Oja updates, no polarity imposed on the delayed synapse.
            if self.plastic and self.lag:
                self.gain += .012*self.x*(past-self.x*self.gain)
                self.gain.clamp_(-1., 1.)
            self.terminal += .003*post[:, None]*(self.x-post[:, None]*self.terminal)
        self.line[self.head] = self.x
        self.head = (self.head+1) % len(self.line)
        return self.level

    def save(self):
        return dict(head=self.head, **{k:getattr(self,k).clone() for k in
                    ("x", "line", "level", "terminal", "gain", "offset", "rest")})

    def restore(self, state):
        self.head = state["head"]
        for key in ("x", "line", "level", "terminal", "gain", "offset", "rest"):
            setattr(self, key, state[key].clone())
