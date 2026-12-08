# Run from ribbon/tree: PAIR=1 PHASE=1 python analysis/paircheck.py  (LOG 2026-12-07 21:24 / 21:57)
import os, sys; sys.path.insert(0, os.getcwd())
import numpy as np, torch
import twisttree as T, treevol as TV
net = TV.Vol(1); T.add_phase(net, 1); T.make_paired(net)
rng = np.random.default_rng(0); K = T.K; M = K // 2
def pos(sh):
    loc = net.local().detach(); L = torch.where(sh.par[:, None], loc.conj()[None], loc[None])
    a, b, c, d = (sh.M[:, i, j, None] for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))); return ((a * L + b) / (c * L + d)).reshape(-1)
for depth in (3, 5, 7):
    n = 2 ** (depth + 1) - 1
    for t in range(3):
        f = rng.integers(0, 2, n); f[0] = 0
        sh = T.Shape(depth, f); sh0 = T.Shape(depth, np.zeros(n, int))
        P1, P0 = pos(sh), pos(sh0)
        dd = (P1[:, None] - P0[None]).abs(); perm = dd.argmin(1); gap = dd.min(1).values.max().item()
        W1 = sh.W(net).detach(); W0 = sh0.W(net).detach()
        err = (W1 - W0[perm][:, perm]).abs().max().item()
        # role check: twisted-parity point m should land on a plain point with the partner's index
        part = torch.tensor([(i // K) * 0 + ((i % K + M) % K if sh.par[i // K] else i % K) for i in range(n * K)])
        roles = (perm % K == part).double().mean().item()
        print(depth, t, 'twisted nodes', int(sh.par.sum()), f'unique match {len(set(perm.tolist())) == n*K}  max pos gap {gap:.1e}  max |W diff| {err:.1e}  roles as predicted {roles:.3f}')
