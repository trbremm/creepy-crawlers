"""Decomposition by FUNCTION (owner: "Decomposition", LOG 2026-12-05): eigen-directions of what each rule clause DEPENDS on, not of where activity
varies (variance directions were 0 of 36 selective and often harmless: LOG 13:30).
For clause c (birth / survive / die / stay dead), on soups + mixed scenes: f_c = sum over c's cells of (2y - 1) x output logit (how right the
volume is there). Its gradient with respect to the depth activity at every site and every settle step gives vectors g (16 numbers);
G_c = sum g g^T is the clause's sensitivity matrix (directions where a nudge changes c's answers). Generalised eigen-problem
G_c w = lambda (G_rest + eps I) w -> top k directions = what c depends on and the others do not. They are projected out at every settle step
(eigen_tools.run) and the error rise on every clause is measured; selective as before (target >= 2 points and >= 2x the largest other).
Spare room: the k directions with the LEAST total sensitivity (G of all clauses); removing them should cost nothing (k = 4, 8), against k random.
Volumes: the exact Life volumes (soup parents 4 / 14 / 24). DEV=cuda optional.  -> results/eigen_function.json"""
import json
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S, eigen_tools as T, eigen_clauses as C
CL = C.CL


def sensitivity(v):
    """-> {clause: G (D x D)}"""
    G = {c: np.zeros((v.D, v.D)) for c in CL}
    for f in ('soup', 'mixed'):
        X, Y = S.TEST[f]; s = S.tt(X); M = C.masks(X); B = s.shape[0]; D = v.D
        for c in CL:
            xs = []; x = s.new_zeros(B, D, S.H, S.H).requires_grad_(); drive = (2 * s - 1)[:, None] * v.win.view(1, D, 1, 1) + v.b.view(1, D, 1, 1)
            ks, kd, ku = v.self_[:, None].detach(), v.down[:, None].detach(), v.up[:, None].detach()
            for _ in range(S.T):
                xp = Fn.pad(x, (1, 1, 1, 1), mode='circular'); pre = Fn.conv2d(xp, ks, groups=D)
                pre = pre + Fn.conv2d(torch.cat([torch.zeros_like(xp[:, :1]), xp[:, :-1]], 1), kd, groups=D) + Fn.conv2d(torch.cat([xp[:, 1:], torch.zeros_like(xp[:, :1])], 1), ku, groups=D)
                x = torch.tanh(pre + drive.detach()); x.retain_grad(); xs.append(x)
            out = torch.einsum('bdhw,d->bhw', x, v.wo.detach()) + v.bo.detach()
            w = torch.tensor((2 * Y - 1) * M[c], dtype=torch.float32, device=s.device); (out * w).sum().backward()
            for xx in xs:
                g = xx.grad.permute(0, 2, 3, 1).reshape(-1, D).cpu().numpy(); G[c] += g.T @ g
    return G


def main():
    out = {}
    for seed in (4, 14, 24):
        v = S.build(torch.load(f'runs/sp_soup_{seed}.pt')); D = v.D; base = C.clause_errors(v); G = sensitivity(v)
        tr = {c: float(np.trace(G[c])) for c in CL}; Gn = {c: G[c] / tr[c] for c in CL}      # each clause's sensitivity scaled to equal total
        row = dict(base=base, lesions=[], spare=[])
        print(f'soup volume {seed}: base error % ' + ' '.join(f'{c} {base[c]:.2f}' for c in CL), flush=True)
        for k in (1, 2, 3):
            for c in CL:
                rest = sum(Gn[g] for g in CL if g != c) / 3 + 1e-4 * np.eye(D); Li = np.linalg.inv(np.linalg.cholesky(rest)); lam, Wt = np.linalg.eigh(Li @ Gn[c] @ Li.T)
                U = T.orth(Li.T @ Wt[:, ::-1][:, :k]); e = C.clause_errors(v, T.proj_out(U)); rise = {g: e[g] - base[g] for g in CL}
                others = max(rise[g] for g in CL if g != c); sel = rise[c] >= 2 and rise[c] >= 2 * max(others, 0.0)
                row['lesions'].append(dict(k=k, clause=c, ratio=lam[::-1][:k].round(2).tolist(), rise=rise, selective=bool(sel)))
                print(f'  k={k} {c:9s} what it depends on removed: rise ' + ' '.join(f'{g} {rise[g]:+6.2f}' for g in CL) + f'   selective {sel}', flush=True)
        Gall = sum(Gn.values()); lam, W = np.linalg.eigh(Gall)
        for k in (4, 8):
            e = C.clause_errors(v, T.proj_out(W[:, :k])); rr = [C.clause_errors(v, T.proj_out(T.orth(np.random.default_rng(7 * seed + r).standard_normal((D, k))))) for r in range(3)]
            sp = dict(k=k, rise={g: e[g] - base[g] for g in CL}, random_rise={g: float(np.mean([q[g] - base[g] for q in rr])) for g in CL}, sensitivity_share=float(lam[:k].sum() / lam.sum()))
            row['spare'].append(sp)
            print(f'  spare room: the {k} least-used directions removed ({100 * sp["sensitivity_share"]:.2f}% of all sensitivity): rise ' + ' '.join(f'{g} {sp["rise"][g]:+6.2f}' for g in CL) + '  | random: ' + ' '.join(f'{g} {sp["random_rise"][g]:+5.1f}' for g in CL), flush=True)
        out[f'soup_{seed}'] = row
    json.dump(out, open('results/eigen_function.json', 'w'), indent=1)
    tot = [l for r in out.values() for l in r['lesions']]
    print('--- selective: ' + ', '.join(f"{c} {sum(l['selective'] for l in tot if l['clause'] == c)}/9" for c in CL) + f"  (total {sum(l['selective'] for l in tot)} of {len(tot)})", flush=True)


if __name__ == '__main__':
    main()
