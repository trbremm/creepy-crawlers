"""Differentiation by passes of clustering (owner's original design, restated 2026-12-06): neurons are ordinary units (own bias, own
strengths, a trigger function) placed in space; links follow from positions; a clustering pass groups neurons by position + what they do,
"repositions and thus recalibrates the weights".
  python clusterpass.py <none|cluster|random|posgrad|shuffle> <seed>  -> one JSON line; results/clusterpass_<arm>_<seed>.json (positions over time, for the viewer)
The world: Life on a 16 x 16 wrapped board. The tissue: a motif of D = 16 neurons above every board cell (the same motif at every cell: one rule
everywhere; that sharing is the only thing imposed). Each neuron has a free position (x, y, depth) relative to its cell. Nothing is wired by hand:
  neuron <- neuron : strength = sender's speaking strength x receiver's listening at that distance (three soft distance bands around 0, 0.7, 1.4);
                     the distance is between the two positions, across neighbouring cells too (reach 2.2);
  neuron <- board  : the board cells are points at depth 0; same rule (own listening bands for the board);
  cell's answer    : every neuron's read-out strength x its nearness to the cell.
So moving a neuron changes all its links at once.
Arms: none    - positions stay where they were scattered at the start;
      cluster - 4 passes (steps 500, 1000, 1500, 2000): k-means (k = 4) on position + tuning (the neuron's mean activity for each of the 18
                kinds of cell: dead / alive x 0..8 live neighbours); every neuron then moves 30% of the way to its cluster's centre;
      random  - control: at the same steps every neuron moves the same distance as it would have, in a random direction;
      posgrad - reference: positions are learned by gradient like the other numbers, no passes;
      shuffle - control: the same pass, but the groups have random members (same sizes): neurons are pulled together without being alike."""
import sys, json, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import spatial as S
from proxdepth import kmeans
torch.set_num_threads(1)
D, R, CB, BW, REACH, PASSES, ETA, KC = 16, 2, torch.tensor([0.0, 0.7, 1.4]), 0.35, 2.2, (500, 1000, 1500, 2000), 0.3, 4
g = torch.arange(-R, R + 1).float(); OFF = torch.stack([g[None].expand(2 * R + 1, -1), g[:, None].expand(-1, 2 * R + 1), torch.zeros(2 * R + 1, 2 * R + 1)], -1)   # [ky, kx] -> (dx, dy, 0)


def bands(r): return torch.exp(-((r[..., None] - CB) / BW) ** 2) * (r[..., None] < REACH)                    # [..., 3]


class Tissue(nn.Module):
    def __init__(self, seed, posgrad=False):
        super().__init__(); q = torch.Generator().manual_seed(seed); r = lambda *s, sc=0.3: nn.Parameter(torch.randn(*s, generator=q) * sc)
        pos = torch.rand(D, 3, generator=q); pos[:, :2] -= 0.5; pos[:, 2] = 0.3 + 1.7 * pos[:, 2]; self.pos = nn.Parameter(pos, requires_grad=posgrad)
        self.speak, self.listen, self.see, self.b, self.wo = r(D, sc=1.0), r(D, 3), r(D, 3, sc=1.0), r(D, sc=0.1), r(D); self.bo = nn.Parameter(torch.zeros(1))

    def kernels(self):
        P = self.pos; rel = P[None, :, None, None] + OFF[None, None] - P[:, None, None, None]; r = rel.norm(dim=-1)                 # [i, j, ky, kx]: sender j in the cell at that offset
        K = (bands(r) * self.listen[:, None, None, None]).sum(-1) * self.speak[None, :, None, None]; K = K * (1 - torch.eye(D)[:, :, None, None] * (OFF.norm(dim=-1) == 0))
        rb = (OFF[None] - P[:, None, None]).norm(dim=-1); Kin = (bands(rb) * self.see[:, None, None]).sum(-1)[:, None]               # board point at that offset -> neuron i
        ro = (P[:, None, None] + OFF[None]).norm(dim=-1); Kout = (self.wo[:, None, None] * torch.exp(-(ro / 0.7) ** 2) * (ro < REACH))[None]   # neuron i in the cell at that offset -> this cell
        return K, Kin, Kout

    def forward(self, s, return_x=False):
        K, Kin, Kout = self.kernels(); pad = lambda y: Fn.pad(y, (R, R, R, R), mode='circular'); drive = Fn.conv2d(pad((2 * s - 1)[:, None]), Kin) + self.b.view(1, D, 1, 1)
        x = s.new_zeros(s.shape[0], D, S.H, S.H)
        for _ in range(S.T): x = torch.tanh(Fn.conv2d(pad(x), K) + drive)
        out = Fn.conv2d(pad(x), Kout)[:, 0] + self.bo
        return (out, x) if return_x else out


@torch.no_grad()
def tuning(v):
    X, _ = S.TEST['soup']; x = v(S.tt(X), return_x=True)[1].numpy(); c = X * 9 + S.nbrs(X)
    return np.stack([np.array([x[:, i][c == k].mean() if (c == k).any() else 0.0 for k in range(18)]) for i in range(D)])   # [D, 18]: mean activity per kind of cell


def features(v):
    P = v.pos.detach().numpy(); T = tuning(v); z = lambda a: (a - a.mean(0)) / (a.std(0) + 1e-6)
    return np.concatenate([z(P), z(T) * np.sqrt(3 / 18)], 1), T


def spread(P, lab): return float(np.mean([np.linalg.norm(P[lab == j] - P[lab == j].mean(0), axis=1).mean() for j in np.unique(lab)]))


def main():
    arm, seed = sys.argv[1], int(sys.argv[2]); steps = int(os.environ.get('STEPS', '2500')); v = Tissue(seed, arm == 'posgrad'); rng = np.random.default_rng(seed)
    opt = torch.optim.Adam([p for p in v.parameters() if p.requires_grad], 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); hist = []; curve = []
    snap = lambda step, note, lab=None: hist.append(dict(step=step, note=note, pos=np.round(v.pos.detach().numpy(), 3).tolist(), speak=np.round(v.speak.detach().numpy(), 3).tolist(), clusters=None if lab is None else [int(l) for l in lab], soup_act=S.score(v, 'act')['soup']))
    snap(0, 'start')
    for it in range(steps):
        if it in PASSES and arm in ('cluster', 'random', 'shuffle'):
            F, _ = features(v); lab = kmeans(F, KC, seed=seed); P = v.pos.detach().numpy()
            if arm == 'shuffle': lab = np.random.default_rng(1000 * seed + it).permutation(lab)                                                     # same group sizes, random membership
            cen = np.stack([P[lab == j].mean(0) for j in range(KC)]); move = ETA * (cen[lab] - P)
            if arm == 'random': d = rng.normal(size=P.shape); move = d / np.linalg.norm(d, axis=1, keepdims=True) * np.linalg.norm(move, axis=1, keepdims=True)
            snap(it, 'before pass', lab)
            with torch.no_grad(): v.pos += torch.tensor(move, dtype=torch.float32)
            snap(it, 'after pass', lab)
        X, Y = S.data('soup', 64, rng); loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if it % 250 == 249: curve.append([it + 1, S.score(v, 'act')['soup']])
    F, T = features(v); lab = kmeans(F, KC, seed=seed); snap(steps, 'end', lab); P = v.pos.detach().numpy()
    r = dict(arm=arm, seed=seed, steps=steps, params=sum(p.numel() for p in v.parameters()), score=S.score(v, 'both'), table=S.rule_table(v), cluster_spread=spread(P, lab),
             pass_cost=[[h['step'], hist[i - 1]['soup_act'], h['soup_act']] for i, h in enumerate(hist) if h['note'] == 'after pass'], curve=curve)
    json.dump(dict(r, history=hist, tuning=np.round(T, 3).tolist()), open(f'results/clusterpass_{arm}_{seed}.json', 'w'))
    if not os.environ.get('NOSAVE'): torch.save(v.state_dict(), f'runs/cp_{arm}_{seed}.pt')
    print(json.dumps(r), flush=True)


if __name__ == '__main__':
    main()
