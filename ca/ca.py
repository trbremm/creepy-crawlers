"""Learn a hidden cellular-automaton rule with a volumetric settling network.
Volume: H x W x D neurons. Each neuron links to its 3x3 neighbours in its own depth layer and the layers just
above and below (a 3x3x3 neighbourhood). The board enters the bottom layer, the volume settles T times, and each
cell's next state is read from its own column.
kind: tied   = the same weights at every location (one rule everywhere)
      untied = every location has its own weights (the original volume net)
      dense  = control: a 2-layer MLP seeing the whole board"""
import sys, json, time, os
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn
torch.set_num_threads(int(os.environ.get('THREADS', '1')))

RULES = {'life': ([3], [2, 3]), 'highlife': ([3, 6], [2, 3]), 'daynight': ([3, 6, 7, 8], [3, 4, 6, 7, 8]), 'seeds': ([2], [])}


def ca_step(b, rule):
    """b: (B,H,W) uint8 torus."""
    B_, S_ = RULES[rule]
    n = sum(np.roll(np.roll(b, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    return (((b == 0) & np.isin(n, B_)) | ((b == 1) & np.isin(n, S_))).astype(np.uint8)


def boards(rng, n, H, rule):
    p = rng.uniform(0.1, 0.6, (n, 1, 1))
    b = (rng.random((n, H, H)) < p).astype(np.uint8)
    # half the boards are evolved a few steps so the net also sees structured (non-soup) states
    k = rng.integers(0, 2, n) * rng.integers(1, 20, n)
    for s in range(k.max()):
        m = k > s; b[m] = ca_step(b[m], rule)
    return b, ca_step(b, rule)


class Vol(nn.Module):
    def __init__(self, kind, H, D=8, T=5):
        super().__init__()
        self.kind, self.H, self.D, self.T = kind, H, D, T
        band = (torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1
        self.register_buffer('band', band[:, :, None, None].float())
        if kind == 'tied':
            self.K = nn.Parameter(torch.randn(D, D, 3, 3) * 0.3)
            self.win = nn.Parameter(torch.randn(1) * 1.0); self.b = nn.Parameter(torch.zeros(D, 1, 1))
            self.wo = nn.Parameter(torch.randn(D) * 0.3); self.bo = nn.Parameter(torch.zeros(1))
        elif kind == 'untied':
            P = H * H
            self.K = nn.Parameter(torch.randn(P, D, D, 9) * 0.3)
            self.win = nn.Parameter(torch.randn(P) * 1.0); self.b = nn.Parameter(torch.zeros(P, D))
            self.wo = nn.Parameter(torch.randn(P, D) * 0.3); self.bo = nn.Parameter(torch.zeros(P))
        else:
            P = H * H; hid = 512
            self.net = nn.Sequential(nn.Linear(P, hid), nn.Tanh(), nn.Linear(hid, hid), nn.Tanh(), nn.Linear(hid, P))

    def forward(self, s):  # s (B,H,W) float -> logits (B,H,W)
        B, H = s.shape[0], s.shape[1]
        if self.kind == 'dense':
            return self.net(s.reshape(B, -1) * 2 - 1).reshape(B, H, H)
        x = s.new_zeros(B, self.D, H, H)
        if self.kind == 'tied':
            K = self.K * self.band
            for _ in range(self.T):
                pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K)
                pre[:, 0] += self.win * (2 * s - 1)
                x = torch.tanh(pre + self.b)
            return torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo
        K = self.K * self.band[..., 0, 0][None, :, :, None]  # (P,D,D,9)
        for _ in range(self.T):
            u = Fn.unfold(Fn.pad(x, (1, 1, 1, 1), mode='circular'), 3)  # (B, D*9, P)
            u = u.view(B, self.D, 9, H * H)
            pre = torch.einsum('bekp,pdek->bdp', u, K)
            pre[:, 0] += self.win * (2 * s.reshape(B, -1) - 1)
            x = torch.tanh(pre + self.b.T[None]).view(B, self.D, H, H)
        return (torch.einsum('bdp,pd->bp', x.view(B, self.D, -1), self.wo) + self.bo).view(B, H, H)


def nparams(m): return sum(p.numel() for p in m.parameters())


def train(kind, rule, seed, H=16, steps=4000, nboards=None, D=8, T=5, bs=64, lr=3e-3):
    rng = np.random.default_rng(seed); torch.manual_seed(seed)
    m = Vol(kind, H, D, T); opt = torch.optim.Adam(m.parameters(), lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    if nboards:
        Xs, Ys = boards(rng, nboards, H, rule)
    for it in range(steps):
        if nboards:
            idx = rng.integers(0, nboards, bs); X, Y = Xs[idx], Ys[idx]
        else:
            X, Y = boards(rng, bs, H, rule)
        X, Y = torch.tensor(X, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32)
        loss = Fn.binary_cross_entropy_with_logits(m(X), Y)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    return m


@torch.no_grad()
def evaluate(m, rule, H=16, seed=999):
    rng = np.random.default_rng(seed); out = {}
    X, Y = boards(rng, 512, H, rule)
    P = (m(torch.tensor(X, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
    out['cell_err'] = float((P != Y).mean()); out['board_ok'] = float((P == Y).all((1, 2)).mean())
    # rule table: P(alive next) by (state, live neighbours)
    n = sum(np.roll(np.roll(X, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    tab = np.full((2, 9), np.nan)
    for st in (0, 1):
        for k in range(9):
            sel = (X == st) & (n == k)
            if sel.sum() > 20: tab[st, k] = P[sel].mean()
    out['table'] = np.round(tab, 3).tolist()
    # closed-loop rollout from soup: steps until the first wrong cell (cap 200)
    rr = []
    b = (rng.random((64, H, H)) < 0.35).astype(np.uint8); s = b.copy()
    alive = np.ones(64, bool); first = np.full(64, 200)
    for t in range(200):
        b = ca_step(b, rule); s = (m(torch.tensor(s, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
        bad = (b != s).any((1, 2)) & alive; first[bad] = t; alive &= ~bad
    out['rollout_med'] = float(np.median(first)); out['rollout_200'] = float((first == 200).mean())
    return out


@torch.no_grad()
def transfer(m, rule, H=64, seed=7):
    """Tied nets only: run on a bigger world than trained on."""
    rng = np.random.default_rng(seed); X, Y = boards(rng, 64, H, rule)
    P = (m(torch.tensor(X, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
    return float((P != Y).mean()), float((P == Y).all((1, 2)).mean())


if __name__ == '__main__':
    kind, rule, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    nb = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != '0' else None
    steps = int(os.environ.get('STEPS', '4000'))
    t0 = time.time(); m = train(kind, rule, seed, nboards=nb, steps=steps)
    r = evaluate(m, rule); r.update(kind=kind, rule=rule, seed=seed, nboards=nb, params=nparams(m), secs=round(time.time() - t0))
    if kind == 'tied': r['big_err'], r['big_ok'] = transfer(m, rule)
    os.makedirs('runs', exist_ok=True)
    torch.save(m.state_dict(), f'runs/{kind}_{rule}_{seed}_{nb}.pt')
    print(json.dumps(r), flush=True)
