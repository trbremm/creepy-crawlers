"""The layered Life volume of spatial.py with EVERY link decided by position (owner, 2026-12-06: the clustering work assumed the
volume was "not wired"; redo it on a volume where links follow from proximity).
  python proxdepth.py train <still|osc|ship|mixed|soup> <seed>   -> runs/pd_<fam>_<seed>.pt, one JSON line
  python proxdepth.py analyse                                    -> results/proxdepth_analysis.json (3 replicates, seeds 10 r + 0..4 as sparith.py)
Neurons sit on a 16 x 16 x D lattice (board x depth, D = 16). A neuron is linked to the 26 neurons around it (and itself), as before, but a
link has no weight of its own. Its strength is
        (how strongly the SENDING neuron speaks)  x  (how much the RECEIVING neuron listens at that distance)
with four distances: 0 (itself), 1, 1.41, 1.73. Left / right / up / down / above / below are not told apart: a neighbour at distance 1 in the
layer above counts like one at distance 1 on the board. What is learned belongs to neurons, not to links: per depth layer (the board plane
shares one rule) one speaking strength, four listening strengths, a bias, an input weight, a read-out weight: 8 numbers per layer, 129 in all
(spatial.py: 30 per layer, 481).
Analysis as sparith.py parts 1-3: parent scores, per-layer ablation profiles, k-means clusters along depth and their contiguity, deleting each
cluster of the mixed volume. Selective = the target family rises >= 2 points and >= 2 x the largest other rise (the eigen_tools criterion).
The same analysis is run on the wired parents runs/sp_*.pt for comparison."""
import sys, json, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import spatial as S
torch.set_num_threads(1)
K1 = torch.tensor([[0., 1, 0], [1, 0, 1], [0, 1, 0]]); K2 = torch.tensor([[1., 0, 1], [0, 0, 0], [1, 0, 1]])


class Prox(nn.Module):
    def __init__(self, D=16, seed=0):
        super().__init__(); g = torch.Generator().manual_seed(seed); r = lambda *s, sc=0.3: nn.Parameter(torch.randn(*s, generator=g) * sc)
        self.speak, self.listen = r(D, sc=1.0), r(D, 4); self.b, self.win, self.wo = r(D, sc=0.1), r(D, sc=1.0), r(D)
        self.bo = nn.Parameter(torch.zeros(1)); self.register_buffer('mask', torch.ones(D)); self.register_buffer('k', torch.stack([K1, K2])[:, None])

    @property
    def D(self): return self.b.shape[0]

    def forward(self, s, return_x=False):
        B, D = s.shape[0], self.D; x = s.new_zeros(B, D, S.H, S.H); v = lambda p: p.view(1, D, 1, 1); m = v(self.mask)
        drive = (2 * s - 1)[:, None] * v(self.win) + v(self.b); ud = lambda y: Fn.pad(y[:, 1:], (0, 0, 0, 0, 0, 1)) + Fn.pad(y[:, :-1], (0, 0, 0, 0, 1, 0))   # layer above + layer below
        for _ in range(S.T):
            e0 = x * v(self.speak); n = Fn.conv2d(Fn.pad(e0, (1, 1, 1, 1), mode='circular').reshape(B * D, 1, S.H + 2, S.H + 2), self.k).reshape(B, D, 2, S.H, S.H); e1, e2 = n[:, :, 0], n[:, :, 1]
            L = self.listen; pre = v(L[:, 0]) * e0 + v(L[:, 1]) * (e1 + ud(e0)) + v(L[:, 2]) * (e2 + ud(e1)) + v(L[:, 3]) * ud(e2)
            x = torch.tanh(pre + drive) * m
        out = torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo
        return (out, x) if return_x else out


KEYS = ['speak', 'listen', 'b', 'win', 'wo', 'bo']


def build(P):
    v = Prox(P['b'].shape[0])
    with torch.no_grad():
        for k in KEYS: getattr(v, k).copy_(P[k])
    return v


def train(fam, seed, D=16, steps=2500):
    v = Prox(D, seed); opt = torch.optim.Adam(v.parameters(), 3e-3); rng = np.random.default_rng(seed); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        X, Y = S.data(fam, 64, rng); loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return v


def kmeans(Xp, k, seed=0, restarts=20):
    best = None
    for rs in range(restarts):
        rng = np.random.default_rng(seed + rs); C = Xp[rng.choice(len(Xp), k, replace=False)]
        for _ in range(50):
            lab = ((Xp[:, None] - C[None]) ** 2).sum(-1).argmin(1); C = np.array([Xp[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        inertia = ((Xp - C[lab]) ** 2).sum()
        if best is None or inertia < best[0]: best = (inertia, lab)
    return best[1]


def nruns(lab): return int(sum(1 for i in range(len(lab)) if i == 0 or lab[i] != lab[i - 1]))


def analyse_one(v):
    """v: a mixed-family volume (Prox or spatial.Layers). -> profile, clusters, contiguity, deletion selectivity, neighbour similarity"""
    fams = ['still', 'osc', 'ship']; base = S.score(v, 'act'); prof = S.ablation_profile(v); lab = kmeans(np.log1p(np.maximum(prof, 0)), 4); rng = np.random.default_rng(0)
    rand = [nruns(rng.permutation(lab)) for _ in range(1000)]; out = dict(base=base, profile=prof.round(3).tolist(), clusters=''.join('ABCD'[l] for l in lab), runs=nruns(lab), runs_random_mean=float(np.mean(rand)), runs_random_p=float(np.mean(np.array(rand) <= nruns(lab))))
    # are neighbouring layers more alike in what they do than layers far apart? correlation of ablation profiles (log scale), adjacent pairs against all other pairs
    lp = np.log1p(np.maximum(prof, 0)); dist = lambda i, j: float(np.abs(lp[i] - lp[j]).sum()); D = len(lp)
    out['profile_gap_adjacent'] = float(np.mean([dist(i, i + 1) for i in range(D - 1)])); out['profile_gap_other'] = float(np.mean([dist(i, j) for i in range(D) for j in range(i + 2, D)]))
    out['delete'] = {}; nsel = 0
    for j in range(4):
        if not (lab == j).any(): continue
        v.mask[:] = 1; v.mask[torch.tensor(lab == j)] = 0; s = S.score(v, 'act'); v.mask[:] = 1; rise = {f: s[f] - base[f] for f in fams}
        top = max(rise, key=rise.get); other = max(x for f, x in rise.items() if f != top); sel = bool(rise[top] >= 2 and rise[top] >= 2 * max(other, 0))
        out['delete']['ABCD'[j]] = dict(layers=[int(i) + 1 for i in np.where(lab == j)[0]], rise={f: round(x, 2) for f, x in rise.items()}, selective_for=top if sel else None); nsel += sel
    out['n_selective'] = nsel; out['n_clusters'] = len(out['delete'])
    return out


def main():
    if sys.argv[1] == 'train':
        fam, seed = sys.argv[2], int(sys.argv[3]); v = train(fam, seed, steps=int(os.environ.get('STEPS', '2500')))
        if not os.environ.get('NOSAVE'): torch.save({k: getattr(v, k).detach().clone() for k in KEYS}, f'runs/pd_{fam}_{seed}.pt')
        print(json.dumps(dict(fam=fam, seed=seed, params=sum(p.numel() for p in v.parameters()), score=S.score(v, 'both'), table=S.rule_table(v) if fam == 'soup' else None)), flush=True); return
    out = dict(baselines=S.baselines(), prox={}, wired={}); FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']
    for rep in range(3):
        for kind, load in (('prox', lambda f, s: build(torch.load(f'runs/pd_{f}_{s}.pt'))), ('wired', lambda f, s: S.build(torch.load(f'runs/sp_{f}_{s}.pt')))):
            try: par = {f: S.score(load(f, 10 * rep + i), 'act') for i, f in enumerate(FAMS)}; a = analyse_one(load('mixed', 10 * rep + 3))
            except FileNotFoundError as e: print('missing', e); continue
            out[kind][rep] = dict(parents=par, mixed=a)
            print(f"{kind} rep {rep}: mixed base {a['base']}  clusters {a['clusters']}  runs {a['runs']} (random {a['runs_random_mean']:.1f}, p {a['runs_random_p']:.3f})  selective {a['n_selective']}/{a['n_clusters']}  profile gap adjacent {a['profile_gap_adjacent']:.2f} / other {a['profile_gap_other']:.2f}", flush=True)
            for f in FAMS: print(f'     parent {f:6s}', ' '.join(f'{k} {x:6.2f}' for k, x in par[f].items()))
            for c, d in a['delete'].items(): print(f"     delete {c} {d['layers']}: {d['rise']} selective for {d['selective_for']}")
    json.dump(out, open('results/proxdepth_analysis.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
