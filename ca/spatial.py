"""Spatial arithmetic between volumes trained on Game of Life pattern families.
A volume: the board plane is shared (one rule everywhere); along depth there are D layers, each linked only to itself and
the layers just above and below (3x3 kernels), each layer sees the board and contributes to the read-out.
A volume is stored as a list of layers, so volumes can be stacked, overlaid with a depth offset, cut and pasted."""
import sys, json, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from ca import ca_step, boards
from volarith import family_boards, FAM
torch.set_num_threads(1)
H, T = 16, 5
DEV = os.environ.get('DEV', 'cpu')   # DEV=cuda to run on the GPU


class Layers(nn.Module):
    """Parameters per layer d: down (from d-1), self, up (from d+1) 3x3 kernels with D_in=1 each; bias, input weight, read-out weight."""
    def __init__(self, D, seed=0):
        super().__init__(); g = torch.Generator().manual_seed(seed)
        r = lambda *s, sc=0.3: nn.Parameter(torch.randn(*s, generator=g) * sc)
        self.down, self.self_, self.up = r(D, 3, 3), r(D, 3, 3), r(D, 3, 3)
        self.b, self.win, self.wo = r(D, sc=0.1), r(D, sc=1.0), r(D)
        self.bo = nn.Parameter(torch.zeros(1)); self.register_buffer('mask', torch.ones(D))

    @property
    def D(self): return self.b.shape[0]

    def forward(self, s, return_x=False):
        B = s.shape[0]; D = self.D; x = s.new_zeros(B, D, H, H); m = self.mask.view(1, D, 1, 1)
        drive = (2 * s - 1)[:, None] * self.win.view(1, D, 1, 1) + self.b.view(1, D, 1, 1)
        k_self, k_down, k_up = self.self_[:, None], self.down[:, None], self.up[:, None]
        for _ in range(T):
            xp = Fn.pad(x, (1, 1, 1, 1), mode='circular')
            pre = Fn.conv2d(xp, k_self, groups=D)
            below = torch.cat([torch.zeros_like(xp[:, :1]), xp[:, :-1]], 1)   # layer d-1 seen by layer d
            above = torch.cat([xp[:, 1:], torch.zeros_like(xp[:, :1])], 1)    # layer d+1 seen by layer d
            pre = pre + Fn.conv2d(below, k_down, groups=D) + Fn.conv2d(above, k_up, groups=D)
            x = torch.tanh(pre + drive) * m
        out = torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo
        return (out, x) if return_x else out


def params(v):
    return {k: getattr(v, k).detach().cpu().clone() for k in ['down', 'self_', 'up', 'b', 'win', 'wo']} | {'bo': v.bo.detach().cpu().clone()}


def build(P):
    v = Layers(P['b'].shape[0])
    with torch.no_grad():
        for k in ['down', 'self_', 'up', 'b', 'win', 'wo', 'bo']: getattr(v, k).copy_(P[k])
    return v.to(DEV)


def overlay(A, B, offset):
    """B placed 'offset' layers above A's bottom; overlapping layers have their parameters added.
    Seams: a parent's down-link at its bottom layer and up-link at its top layer always faced zero padding in training,
    so they are untrained (still at random init). They are removed wherever the parent now has a neighbour."""
    DA, DB = A['b'].shape[0], B['b'].shape[0]; D = max(DA, offset + DB); out = {}
    for k in ['down', 'self_', 'up', 'b', 'win', 'wo']:
        z = torch.zeros((D,) + A[k].shape[1:]); z[:DA] += A[k]; z[offset:offset + DB] += B[k]; out[k] = z
    out['bo'] = A['bo'] + B['bo']
    if offset > 0: out['down'][offset] -= B['down'][0]               # B's bottom now sits on A
    if DA < D: out['up'][DA - 1] -= A['up'][DA - 1]                  # A's top now has B above it
    if offset + DB < D: out['up'][offset + DB - 1] -= B['up'][DB - 1]  # B ends inside A
    out['down'][0] = 0; out['up'][D - 1] = 0                         # outermost links face padding; zero for clarity
    return out


# 'banded' training: each family gets its own band of depth. A batch of one family runs with only its band switched on;
# a fraction P_ALL of batches are mixed scenes with every layer on, so the bands also learn to share one read-out.
BANDS = {'still': list(range(0, 4)), 'osc': list(range(4, 10)), 'ship': list(range(10, 16))}
P_ALL = 0.25


def train(fam, D=16, steps=2500, seed=0):
    v = Layers(D, seed).to(DEV); opt = torch.optim.Adam(v.parameters(), 3e-3); rng = np.random.default_rng(seed)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        if fam == 'banded':
            v.mask[:] = 1
            if rng.random() < P_ALL: X, Y = data('mixed', 64, rng)
            else:
                f = ['still', 'osc', 'ship'][rng.integers(3)]; X, Y = data(f, 64, rng)
                v.mask[:] = 0; v.mask[BANDS[f]] = 1
        else:
            X, Y = data(fam, 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(v(tt(X)), tt(Y))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    v.mask[:] = 1
    return v


def train_counter(D=16, steps=2500, seed=0, fam='soup'):
    """A 'tool' volume: the same layer format, trained to report each cell's own state and live-neighbour count
    (18 classes) through a separate 1x1 head, on boards of family `fam` (default random soups; 'mixed' = family scenes
    only, which never show some classes). Its own scalar read-out (wo, bo) is left at zero.
    Returns v, head, info: 18-class accuracy on soups (acc18, the old number), on mixed scenes, and per class on soups."""
    v = Layers(D, seed).to(DEV); head = nn.Conv2d(D, 18, 1).to(DEV)
    opt = torch.optim.Adam(list(v.parameters()) + list(head.parameters()), 3e-3); rng = np.random.default_rng(seed)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        X, _ = data(fam, 64, rng); y = torch.tensor(X * 9 + nbrs(X), dtype=torch.long, device=DEV)   # data('soup') == boards(...)
        _, x = v(tt(X), return_x=True); loss = Fn.cross_entropy(head(x), y)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    info = {}
    for name, (X, _) in [('soup', boards(np.random.default_rng(9), 256, H, 'life')), ('mixed', data('mixed', 256, np.random.default_rng(9)))]:
        y = X * 9 + nbrs(X)
        with torch.no_grad(): pr = head(v(tt(X), return_x=True)[1]).argmax(1).cpu().numpy()
        info[f'acc18_{name}'] = float((pr == y).mean())
        if name == 'soup':
            info['acc_per_class_soup'] = {f"{'alive' if c >= 9 else 'dead'}-{c % 9}": (round(float((pr == y)[y == c].mean()), 3) if (y == c).any() else None) for c in range(18)}
    info['acc18'] = info['acc18_soup']
    with torch.no_grad(): v.wo.zero_(); v.bo.zero_()
    return v, head, info


def data(fam, n, rng):
    if fam == 'soup': return boards(rng, n, H, 'life')
    if fam == 'mixed': return family_boards(['still', 'osc', 'ship'], n, rng)
    return family_boards(fam, n, rng)


def tt(a): return torch.tensor(a, dtype=torch.float32, device=DEV)


def nbrs(X): return sum(np.roll(np.roll(X, i, -2), j, -1) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))


TEST = {f: data(f, 256, np.random.default_rng(900 + i)) for i, f in enumerate(['still', 'osc', 'ship', 'mixed', 'soup'])}
# 'active' cells: alive, or with at least one live neighbour. All other cells are trivially dead next step, so error on
# all cells mostly measures the empty background (on family boards ~6% of cells are alive and a copy-the-input
# predictor scores 0% on still lifes). Active-cell error is the informative number.
ACTIVE = {f: (X == 1) | (nbrs(X) > 0) for f, (X, Y) in TEST.items()}


@torch.no_grad()
def predict(v, f): return (v(tt(TEST[f][0])) > 0).cpu().numpy()


@torch.no_grad()
def score(v, which='cell'):
    """% wrong cells per test set. which='cell': all cells; 'act': active cells only; 'both': {'cell':..,'act':..}."""
    if which == 'both': return dict(cell=score(v, 'cell'), act=score(v, 'act'))
    out = {}
    for f, (X, Y) in TEST.items():
        wrong = predict(v, f) != Y
        out[f] = round(100 * float(wrong[ACTIVE[f]].mean() if which == 'act' else wrong.mean()), 3)
    return out


@torch.no_grad()
def rule_table(v, f='soup'):
    """Rule-table probe (REVIEW 2026-11-30): fraction of cells predicted alive next step, per own state (dead, alive) x
    live-neighbour count 0..8, on the test set of family f. None where the test set has no such cell.
    Life's true table: dead -> alive only at 3; alive -> alive at 2 or 3."""
    X, _ = TEST[f]; Pr = predict(v, f); n = nbrs(X)
    return [[(round(float(Pr[(X == s) & (n == k)].mean()), 3) if ((X == s) & (n == k)).any() else None) for k in range(9)] for s in (0, 1)]


LIFE_TABLE = [[int(k == 3) for k in range(9)], [int(k in (2, 3)) for k in range(9)]]


def baselines():
    """Error of trivial predictors, for scale: all dead, copy the input."""
    out = {}
    for name, pred in [('all_dead', lambda X: np.zeros_like(X)), ('copy_input', lambda X: X)]:
        for which in ('cell', 'act'):
            out[f'{name}:{which}'] = {f: round(100 * float(((pred(X) != Y)[ACTIVE[f]] if which == 'act' else (pred(X) != Y)).mean()), 3)
                                      for f, (X, Y) in TEST.items()}
    return out


@torch.no_grad()
def ablation_profile(v, which='act'):
    """Per layer: error increase (percentage points, active cells) on each family when that layer is switched off."""
    base = score(v, which); prof = []
    for d in range(v.D):
        v.mask[d] = 0; s = score(v, which); v.mask[d] = 1
        prof.append([s[f] - base[f] for f in ['still', 'osc', 'ship']])
    return np.array(prof)


if __name__ == '__main__':
    fam, seed = sys.argv[1], int(sys.argv[2])
    if fam == 'counter':   # env CDATA=mixed: train the counter on family scenes only -> runs/sp_counterfam_<seed>.pt
        cd = os.environ.get('CDATA', 'soup')
        v, head, info = train_counter(seed=seed, fam=cd)
        torch.save(params(v) | {'head_w': head.weight.detach().cpu(), 'head_b': head.bias.detach().cpu()},
                   f"runs/sp_counter{'' if cd == 'soup' else 'fam'}_{seed}.pt")
        print(json.dumps(dict(fam=fam, data=cd, seed=seed, dev=DEV) | info), flush=True); sys.exit()
    D_, ST = int(os.environ.get('D', '16')), int(os.environ.get('STEPS', '2500'))   # env D, STEPS: other depths / budgets
    v = train(fam, D=D_, steps=ST, seed=seed)
    name = f'sp_{fam}_{seed}' if (D_, ST) == (16, 2500) else f'sp_{fam}_D{D_}_S{ST}_{seed}'
    torch.save(params(v), f'runs/{name}.pt')
    print(json.dumps(dict(fam=fam, seed=seed, D=D_, steps=ST, dev=DEV, score=score(v, 'both'))), flush=True)
