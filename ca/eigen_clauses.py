"""Eigen-decomposition by RULE CLAUSE instead of pattern family (LOG 2026-12-05: family 'tools' were 0 of 27 selective; a Life volume stores the
rule, and families differ only in which clauses they use). Cells of soups + mixed scenes, split by what Life does to them:
  birth (dead, 3 neighbours), survive (alive, 2-3), die (alive, other counts, at least 1 neighbour or alone), stay_dead (dead, 1-8 neighbours but not 3).
For each clause: generalised eigen-problem (its depth-vector covariance against the other clauses'), top k directions projected out at every
settle step; error rise on every clause. Selective = target rises >= 2 points and >= 2x the largest other rise. Same volumes and controls as eigen_tools.py.
  DEV=cuda python eigen_clauses.py  -> results/eigen_clauses.json"""
import json
import numpy as np, torch
import spatial as S, eigen_tools as T
CL = ['birth', 'survive', 'die', 'stay_dead']


def masks(X):
    n = S.nbrs(X); return dict(birth=(X == 0) & (n == 3), survive=(X == 1) & ((n == 2) | (n == 3)), die=(X == 1) & (n != 2) & (n != 3), stay_dead=(X == 0) & (n > 0) & (n != 3))


@torch.no_grad()
def clause_errors(v, P=None):
    tot = {c: [0, 0] for c in CL}
    for f in ('soup', 'mixed'):
        X, Y = S.TEST[f]; pr = (T.run(v, S.tt(X), P)[0] > 0).cpu().numpy(); M = masks(X)
        for c in CL: tot[c][0] += int((pr != Y)[M[c]].sum()); tot[c][1] += int(M[c].sum())
    return {c: 100 * a / max(b, 1) for c, (a, b) in tot.items()}


@torch.no_grad()
def clause_vectors(v):
    out = {c: [] for c in CL}
    for f in ('soup', 'mixed'):
        X, _ = S.TEST[f]; x = T.run(v, S.tt(X))[1].cpu().numpy().transpose(0, 2, 3, 1); M = masks(X)
        for c in CL: out[c].append(x[M[c]])
    return {c: np.concatenate(out[c]) for c in CL}


def main():
    out = {}; fam = __import__('os').environ.get('VOL', 'mixed'); seeds = dict(mixed=(3, 13, 23), soup=(4, 14, 24))[fam]
    for seed in seeds:
        v = S.build(torch.load(f'runs/sp_{fam}_{seed}.pt')); D = v.D; base = clause_errors(v); vec = clause_vectors(v); C = {c: np.cov(vec[c].T) for c in CL}
        row = dict(base=base, counts={c: int(len(vec[c])) for c in CL}, lesions=[])
        print(f'{fam} volume {seed}: base error % ' + ' '.join(f'{c} {base[c]:.2f}' for c in CL) + '   cells ' + ' '.join(f'{c} {len(vec[c])}' for c in CL), flush=True)
        for k in (1, 2, 3):
            for c in CL:
                rest = sum(C[g] for g in CL if g != c) / 3 + 1e-3 * np.eye(D); Li = np.linalg.inv(np.linalg.cholesky(rest)); lam, Wt = np.linalg.eigh(Li @ C[c] @ Li.T)
                U = T.orth(Li.T @ Wt[:, ::-1][:, :k]); e = clause_errors(v, T.proj_out(U)); rise = {g: e[g] - base[g] for g in CL}
                others = max(rise[g] for g in CL if g != c); sel = rise[c] >= 2 and rise[c] >= 2 * max(others, 0.0)
                rnd = [clause_errors(v, T.proj_out(T.orth(np.random.default_rng(100 * seed + 10 * k + r).standard_normal((D, k))))) for r in range(3)]
                rr = {g: float(np.mean([q[g] - base[g] for q in rnd])) for g in CL}
                row['lesions'].append(dict(k=k, clause=c, rise=rise, selective=bool(sel), random_rise_mean=rr))
                print(f'  k={k} {c:9s} directions removed: rise ' + ' '.join(f'{g} {rise[g]:+6.2f}' for g in CL) + f'   selective {sel}   | random: ' + ' '.join(f'{g} {rr[g]:+5.2f}' for g in CL), flush=True)
        out[f'{fam}_{seed}'] = row
    json.dump(out, open(f'results/eigen_clauses{"" if fam == "mixed" else "_" + fam}.json', 'w'), indent=1)
    tot = [l for r in out.values() for l in r['lesions']]
    print('--- selective: ' + ', '.join(f"{c} {sum(l['selective'] for l in tot if l['clause'] == c)}/9" for c in CL) + f"  (total {sum(l['selective'] for l in tot)} of {len(tot)})", flush=True)


if __name__ == '__main__':
    main()
