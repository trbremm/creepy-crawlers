"""Every neuron its own settings (owner, 2026-12-06: "I thought those specializations would still emerge, because they would still accumulate
weight and have a trigger function like artificial neurons").   python proxfree.py <soup|mixed> <seed> <pull>  -> runs/pf_<fam>_<seed>_p<pull>.pt, one JSON line
The volume of proxdepth.py (16 x 16 x 16 neurons, links decided by position: strength = sender's speaking strength x receiver's listening at
that distance), but nothing is shared: each of the 4,096 neurons has its OWN 8 numbers (speak, 4 x listen, bias, input weight, read-out weight).
No sheets, no copies. `pull` > 0 adds one thing: neighbouring neurons are drawn towards having similar settings (a penalty on the squared
difference between each neuron's numbers and those of its 6 nearest neighbours), so that regions of like neurons can form.
Reported: Life error; and how alike neighbours ended up, as (mean squared difference between neighbours) / (between random pairs), per
direction (along the board, along depth). 1 = neighbours are no more alike than strangers."""
import sys, json, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import spatial as S
from proxdepth import K1, K2
torch.set_num_threads(1)
H = S.H


class Free(nn.Module):
    def __init__(self, D=16, seed=0):
        super().__init__(); g = torch.Generator().manual_seed(seed); r = lambda *s, sc=0.3: nn.Parameter(torch.randn(*s, generator=g) * sc)
        self.speak, self.listen = r(D, H, H, sc=1.0), r(4, D, H, H); self.b, self.win, self.wo = r(D, H, H, sc=0.1), r(D, H, H, sc=1.0), r(D, H, H)
        self.bo = nn.Parameter(torch.zeros(1)); self.register_buffer('mask', torch.ones(D)); self.register_buffer('k', torch.stack([K1, K2])[:, None])

    @property
    def D(self): return self.b.shape[0]

    def forward(self, s, return_x=False):
        B, D = s.shape[0], self.D; x = s.new_zeros(B, D, H, H); m = self.mask.view(1, D, 1, 1); drive = (2 * s - 1)[:, None] * self.win + self.b
        ud = lambda y: Fn.pad(y[:, 1:], (0, 0, 0, 0, 0, 1)) + Fn.pad(y[:, :-1], (0, 0, 0, 0, 1, 0)); L = self.listen
        for _ in range(S.T):
            e0 = x * self.speak; n = Fn.conv2d(Fn.pad(e0, (1, 1, 1, 1), mode='circular').reshape(B * D, 1, H + 2, H + 2), self.k).reshape(B, D, 2, H, H); e1, e2 = n[:, :, 0], n[:, :, 1]
            x = torch.tanh(L[0] * e0 + L[1] * (e1 + ud(e0)) + L[2] * (e2 + ud(e1)) + L[3] * ud(e2) + drive) * m
        out = (x * self.wo).sum(1) + self.bo
        return (out, x) if return_x else out

    def settings(self): return torch.cat([self.speak[None], self.listen, self.b[None], self.win[None], self.wo[None]], 0)       # [8, D, H, H]

    def unlike(self):                                                                                                           # mean squared difference to the 6 nearest neighbours
        P = self.settings(); return ((P[:, 1:] - P[:, :-1]) ** 2).mean() + ((P - P.roll(1, 2)) ** 2).mean() + ((P - P.roll(1, 3)) ** 2).mean()


def likeness(v, rng):
    P = v.settings().detach(); P = (P - P.mean((1, 2, 3), keepdim=True)) / P.std((1, 2, 3), keepdim=True); flat = P.reshape(8, -1)
    i, j = rng.integers(0, flat.shape[1], (2, 20000)); rnd = float(((flat[:, i] - flat[:, j]) ** 2).mean())
    return dict(board=float((((P - P.roll(1, 2)) ** 2).mean() + ((P - P.roll(1, 3)) ** 2).mean()) / 2) / rnd, depth=float(((P[:, 1:] - P[:, :-1]) ** 2).mean()) / rnd)


def main():
    fam, seed, pull = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); steps = int(os.environ.get('STEPS', '2500'))
    v = Free(16, seed); opt = torch.optim.Adam(v.parameters(), 3e-3); rng = np.random.default_rng(seed); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        X, Y = S.data(fam, 64, rng); loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y)) + pull * v.unlike(); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    if not os.environ.get('NOSAVE'): torch.save(dict(settings=v.settings().detach(), bo=v.bo.detach()), f'runs/pf_{fam}_{seed}_p{pull:g}.pt')
    print(json.dumps(dict(fam=fam, seed=seed, pull=pull, steps=steps, params=sum(p.numel() for p in v.parameters()), score=S.score(v, 'both'), likeness=likeness(v, np.random.default_rng(1)), table=S.rule_table(v) if fam == 'soup' else None)), flush=True)


if __name__ == '__main__':
    main()
