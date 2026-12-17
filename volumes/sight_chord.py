"""Online, unlabeled sensory projections and one unsupervised output point."""
import torch

from volumes.chord_receiver import Receiver


def hebb(w, pre, post, rate):
    """Normalized correlation, one synaptic vector per receiving point."""
    updated = w + rate * post[..., None] * pre
    return updated / updated.norm(dim=-1, keepdim=True).clamp_min(1e-8)


class Sight:
    def __init__(self, rings, starts, board, seed, batch):
        self.rings = rings
        self.h = [s.clone() for s in starts]
        self.arrows = [r.arrows(h) for r, h in zip(rings, self.h)]
        gen = torch.Generator().manual_seed(seed)
        self.w = torch.nn.functional.normalize(torch.randn(3, 5, generator=gen))
        self.terminal = torch.nn.functional.normalize(torch.randn(1, len(board["idx"]), generator=gen))
        self.region = Receiver(board, batch)
        self.mean = torch.zeros_like(self.region.x)
        self.level = torch.zeros(batch)

    def see(self, light, learn=False):
        drive = light @ self.w.T
        current = []
        for j, ring in enumerate(self.rings):
            field = self.arrows[j][:, -1:].clone()
            field[:, 0, 0] += .35 * drive[:, j]
            self.h[j], self.arrows[j] = ring.step(self.h[j], field)
            current.append(self.arrows[j][:, 4, 0])
        samples = torch.stack(current, 1)
        if learn:
            self.w = hebb(self.w, light, samples[0], .012)
        return samples

    def hear(self, samples, learn=False):
        self.region.step(samples)
        self.mean += .02 * (self.region.x-self.mean)
        centered = self.region.x-self.mean
        post = (centered @ self.terminal.T).flatten()
        self.level += .08*(post-self.level)
        if learn:
            self.terminal = hebb(self.terminal, centered, post, .003)
        return self.level

    def save(self):
        return dict(h=[h.clone() for h in self.h], w=self.w.clone(),
                    terminal=self.terminal.clone(), state=self.region.checkpoint(),
                    mean=self.mean.clone(), level=self.level.clone())

    def restore(self, saved):
        self.h = [h.clone() for h in saved["h"]]
        self.arrows = [r.arrows(h) for r, h in zip(self.rings, self.h)]
        self.w = saved["w"].clone()
        self.terminal = saved["terminal"].clone()
        self.region.restore(saved["state"])
        self.mean = saved["mean"].clone()
        self.level = saved["level"].clone()
