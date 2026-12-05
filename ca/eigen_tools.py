"""Eigen-decomposition as the clustering step of the foundation (owner, 2026-12-05: "We haven't touched our foundation in a while. Could this
maybe be used as a strategy in the clustering part of the volume training and combining?" -> "3 tickles me more right now").
Earlier (LOG 2026-12-01): k-means clusters of a mixed volume's layers were never selective (0 of 12 clusters hurt only one family); they encoded
importance, not family. Here the volume's ACTIVITY is decomposed instead of its layers:
  at every board site the settled activity is a vector across depth (16 numbers). For family f, the generalised eigen-problem
  C_f w = lambda (C_rest + eps I) w   (C = covariance of those vectors on active cells of f's scenes / of the other two families' scenes)
  gives directions that are active on f relative to the rest. The top k of them are "f's tool".
Lesion: those k directions are projected out of the activity at EVERY settle step (inside the dynamics, not just at the read-out). Measure the
error increase on each family (active cells). Selective = the target family rises by >= 2 points and by >= 2x the largest rise of the others.
Controls: k random directions (5 draws), and the k highest-variance directions of all families pooled (plain PCA, not selective by design).
Volumes: the three mixed parents (runs/sp_mixed_3 / 13 / 23). DEV=cuda optional.
  DEV=cuda python eigen_tools.py   -> results/eigen_tools.json"""
import json, os
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(2)
FAM3 = ['still', 'osc', 'ship']


@torch.no_grad()
def run(v, s, P=None):
    """spatial.Layers.forward with an optional projection P (D x D) applied to the depth vector at every site after every settle step."""
    B = s.shape[0]; D = v.D; x = s.new_zeros(B, D, S.H, S.H)
    drive = (2 * s - 1)[:, None] * v.win.view(1, D, 1, 1) + v.b.view(1, D, 1, 1); ks, kd, ku = v.self_[:, None], v.down[:, None], v.up[:, None]
    for _ in range(S.T):
        xp = Fn.pad(x, (1, 1, 1, 1), mode='circular'); pre = Fn.conv2d(xp, ks, groups=D)
        pre = pre + Fn.conv2d(torch.cat([torch.zeros_like(xp[:, :1]), xp[:, :-1]], 1), kd, groups=D) + Fn.conv2d(torch.cat([xp[:, 1:], torch.zeros_like(xp[:, :1])], 1), ku, groups=D)
        x = torch.tanh(pre + drive)
        if P is not None: x = torch.einsum('de,behw->bdhw', P, x)
    return torch.einsum('bdhw,d->bhw', x, v.wo) + v.bo, x


@torch.no_grad()
def errors(v, P=None):
    out = {}
    for f in FAM3:
        X, Y = S.TEST[f]; pr = (run(v, S.tt(X), P)[0] > 0).cpu().numpy(); out[f] = 100 * float((pr != Y)[S.ACTIVE[f]].mean())
    return out


@torch.no_grad()
def depth_vectors(v, f):
    X, _ = S.TEST[f]; x = run(v, S.tt(X))[1].cpu().numpy()            # B, D, H, W
    return x.transpose(0, 2, 3, 1)[S.ACTIVE[f]]                         # n, D  (active cells only)


def proj_out(U):   # U: D x k orthonormal -> projection removing span(U)
    return torch.tensor(np.eye(U.shape[0]) - U @ U.T, dtype=torch.float32, device=S.DEV)


def orth(W): q, _ = np.linalg.qr(W); return q


def main():
    out = {}
    for seed in (3, 13, 23):
        v = S.build(torch.load(f'runs/sp_mixed_{seed}.pt')); base = errors(v); D = v.D
        vec = {f: depth_vectors(v, f) for f in FAM3}; C = {f: np.cov(vec[f].T) for f in FAM3}; pooled = np.cov(np.concatenate([vec[f] for f in FAM3]).T)
        row = dict(base=base, lesions=[])
        print(f'mixed volume {seed}: base error % (active cells) ' + ' '.join(f'{f} {base[f]:.2f}' for f in FAM3), flush=True)
        for k in (1, 2, 3):
            for f in FAM3:
                rest = sum(C[g] for g in FAM3 if g != f) / 2 + 1e-3 * np.eye(D)
                L = np.linalg.cholesky(rest); Li = np.linalg.inv(L); lam, Wt = np.linalg.eigh(Li @ C[f] @ Li.T)   # generalised eigen-problem, whitened
                W = Li.T @ Wt[:, ::-1][:, :k]; U = orth(W)
                e = errors(v, proj_out(U)); rise = {g: e[g] - base[g] for g in FAM3}; others = max(rise[g] for g in FAM3 if g != f)
                sel = rise[f] >= 2 and rise[f] >= 2 * max(others, 0.0)
                rnd = []
                for r in range(5):
                    Ur = orth(np.random.default_rng(100 * seed + 10 * k + r).standard_normal((D, k))); er = errors(v, proj_out(Ur)); rnd.append({g: er[g] - base[g] for g in FAM3})
                row['lesions'].append(dict(k=k, family=f, eigvals=lam[::-1][:k].round(2).tolist(), rise=rise, selective=bool(sel), random_rise_mean={g: float(np.mean([q[g] for q in rnd])) for g in FAM3}))
                print(f'  k={k} {f:5s} tool removed: rise ' + ' '.join(f'{g} {rise[g]:+6.2f}' for g in FAM3) + f'   selective {sel}   | random k dirs: ' + ' '.join(f"{g} {np.mean([q[g] for q in rnd]):+5.2f}" for g in FAM3), flush=True)
            lam, Wp = np.linalg.eigh(pooled); Up = Wp[:, ::-1][:, :k]; ep = errors(v, proj_out(Up))
            row['lesions'].append(dict(k=k, family='pca_top', rise={g: ep[g] - base[g] for g in FAM3}))
            print(f'  k={k} plain top-variance dirs removed: rise ' + ' '.join(f'{g} {ep[g] - base[g]:+6.2f}' for g in FAM3), flush=True)
        out[f'mixed_{seed}'] = row
    json.dump(out, open('results/eigen_tools.json', 'w'), indent=1)
    tot = [l for r in out.values() for l in r['lesions'] if l['family'] in FAM3]
    print(f"--- selective tools: {sum(l['selective'] for l in tot)} of {len(tot)} (by k: " + ', '.join(f"k={k}: {sum(l['selective'] for l in tot if l['k'] == k)}/9" for k in (1, 2, 3)) + ')', flush=True)


if __name__ == '__main__':
    main()
