"""Local contact plasticity among three live field rings. No pattern store outside the contacts."""
import torch
from library.fieldpart import PT


class Junction:
    def __init__(self, rings, starts):
        self.rings = rings
        self.h = [s.clone() for s in starts]
        self.sites = [torch.where(r.sl == 4)[0] for r in rings]
        self.mask = (torch.arange(48)[:, None]//16 != torch.arange(48)//16).float()
        self.mean = self.read()
        self.links = torch.zeros(len(self.mean), 48, 48)

    def read(self):
        return torch.cat([h[:, i] for h, i in zip(self.h, self.sites)], 1)

    def step(self, light, learn=False):
        delta = self.read() - self.mean
        drive = self.links.bmm(delta.unsqueeze(-1)).squeeze(-1)
        self.contact = drive
        if learn:
            self.mean += .02*delta
            self.links.lerp_(delta[:, :, None]*delta[:, None, :]*self.mask/16, .005)
        incident = light.flatten(1) + drive
        signal = []
        for j, (r, h, ids) in enumerate(zip(self.rings, self.h, self.sites)):
            # CloudStrip.step with an additive current at the 16 contacted sites.
            field = r.arrows(h)[:, -1]
            current = r.A*h + h @ r.W.T + r.base
            current[:, ids] += incident[:, j*16:(j+1)*16]
            hn = (1-PT.ALPHA)*h + PT.ALPHA*torch.tanh(current)
            self.h[j] = torch.where(r.isf[None], field @ r.fw[:, 0].T, hn)
            signal.append(r.arrows(self.h[j])[:, 4, 0])
        return torch.stack(signal, 1)

    def save(self):
        return [v.clone() for v in (*self.h, self.mean, self.links)]

    def restore(self, state):
        *self.h, self.mean, self.links = [v.clone() for v in state]
