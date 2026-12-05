"""Using the function-based tools (LOG 2026-12-05 13:50; owner: "Do both"):
  1  TRANSPLANT  volume 24's birth directions (k = 2) given to a still-life volume (trained only on still lifes: it never sees a birth). The two run
     side by side, each with its own dynamics; only a new read-out is trained (per site, linear, 400 steps on soups). Arms: still alone; + volume
     24's 2 birth directions only; + 2 random directions of volume 24; + volume 24 minus its birth directions (14); + volume 24 in full (16).
  2  SPARE ROOM  Life volume 4 learns a second rule (Seeds: born with exactly 2, nobody survives) through a second read-out that may look only at
     4 directions of its depth activity: its 4 least-used directions (spare room), 4 random, its 4 most-used, or all 16 ("free"). The whole volume
     and both read-outs train on Life + Seeds together (1500 steps, lr 1e-3); then Life's clause errors (damage) and Seeds' error are measured.
  DEV=cuda python eigen_combine.py  -> results/eigen_combine.json"""
import json
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
import spatial as S, eigen_tools as T, eigen_clauses as C, eigen_function as EF
from ca import ca_step
torch.set_num_threads(2)
CL = C.CL


def gen_dirs(G, target, k):
    Gn = {c: G[c] / np.trace(G[c]) for c in CL}; D = Gn[target].shape[0]
    rest = sum(Gn[g] for g in CL if g != target) / 3 + 1e-4 * np.eye(D); Li = np.linalg.inv(np.linalg.cholesky(rest)); lam, W = np.linalg.eigh(Li @ Gn[target] @ Li.T)
    return T.orth(Li.T @ W[:, ::-1][:, :k])


def clause_err_from_logits(logit_fn):
    tot = {c: [0, 0] for c in CL}
    for f in ('soup', 'mixed'):
        X, Y = S.TEST[f]; pr = (logit_fn(X) > 0); M = C.masks(X)
        for c in CL: tot[c][0] += int((pr != Y)[M[c]].sum()); tot[c][1] += int(M[c].sum())
    return {c: 100 * a / max(b, 1) for c, (a, b) in tot.items()}


@torch.no_grad()
def feats(vols, projs, X):
    out = []
    for v, P in zip(vols, projs):
        x = T.run(v, S.tt(X))[1]
        out.append(x if P is None else torch.einsum('dk,bdhw->bkhw', P, x))
    return torch.cat(out, 1)


def readout(vols, projs, steps=400, seed=0):
    rng = np.random.default_rng(seed); X, Y = S.data('soup', 2048, rng); Fx = feats(vols, projs, X); Yt = S.tt(Y)
    torch.manual_seed(seed); w = torch.zeros(Fx.shape[1], device=Fx.device, requires_grad=True); b = torch.zeros(1, device=Fx.device, requires_grad=True); opt = torch.optim.Adam([w, b], 1e-2)
    for _ in range(steps):
        i = torch.randint(0, len(Fx), (128,), device=Fx.device); loss = Fn.binary_cross_entropy_with_logits(torch.einsum('bkhw,k->bhw', Fx[i], w) + b, Yt[i])
        opt.zero_grad(); loss.backward(); opt.step()
    return clause_err_from_logits(lambda Xt: (torch.einsum('bkhw,k->bhw', feats(vols, projs, Xt), w.detach()) + b.detach()).cpu().numpy())


def transplant():
    v24 = S.build(torch.load('runs/sp_soup_24.pt')); Ub = torch.tensor(gen_dirs(EF.sensitivity(v24), 'birth', 2), dtype=torch.float32, device=S.DEV)
    comp = torch.tensor(np.linalg.svd(np.eye(16) - Ub.cpu().numpy() @ Ub.cpu().numpy().T)[0][:, :14], dtype=torch.float32, device=S.DEV)
    out = {}
    for seed in (0, 10, 20):
        st = S.build(torch.load(f'runs/sp_still_{seed}.pt')); Ur = torch.tensor(T.orth(np.random.default_rng(seed).standard_normal((16, 2))), dtype=torch.float32, device=S.DEV)
        arms = {'still alone': ([st], [None]), '+ birth dirs (2)': ([st, v24], [None, Ub]), '+ random dirs (2)': ([st, v24], [None, Ur]),
                '+ all but birth (14)': ([st, v24], [None, comp]), '+ volume 24 in full (16)': ([st, v24], [None, None])}
        row = {}
        for name, (vols, projs) in arms.items():
            e = readout(vols, projs, seed=seed); row[name] = e
            print(f'still volume {seed:2d} {name:26s} error % ' + ' '.join(f'{c} {e[c]:6.2f}' for c in CL), flush=True)
        out[f'still_{seed}'] = row
    return out


def spare(seed_list=(1, 2, 3), steps=1500, rehearse=True):   # rehearse=False: learn Seeds AFTER Life with no Life loss (forgetting test, LOG 2026-12-05 14:30)
    v0 = S.build(torch.load('runs/sp_soup_4.pt')); G = EF.sensitivity(v0); Gall = sum(G[c] / np.trace(G[c]) for c in CL); lam, W = np.linalg.eigh(Gall)
    subs = dict(spare=W[:, :4], most_used=W[:, -4:], random=T.orth(np.random.default_rng(99).standard_normal((16, 4))), free=np.eye(16))
    out = {}
    for name, Usub in subs.items():
        for seed in seed_list:
            torch.manual_seed(seed); rng = np.random.default_rng(seed); v = S.build(torch.load('runs/sp_soup_4.pt')); U = torch.tensor(Usub, dtype=torch.float32, device=S.DEV)
            w2 = nn.Parameter(torch.zeros(U.shape[1], device=S.DEV)); b2 = nn.Parameter(torch.zeros(1, device=S.DEV)); opt = torch.optim.Adam(list(v.parameters()) + [w2, b2], 1e-3)
            for _ in range(steps):
                X, Y = S.data('soup', 64, rng); Ys = ca_step(X, 'seeds'); out1, x = v(S.tt(X), return_x=True)
                out2 = torch.einsum('dk,bdhw->bkhw', U, x); out2 = torch.einsum('bkhw,k->bhw', out2, w2) + b2
                loss = (Fn.binary_cross_entropy_with_logits(out1, S.tt(Y)) if rehearse else 0.0) + Fn.binary_cross_entropy_with_logits(out2, S.tt(Ys)); opt.zero_grad(); loss.backward(); opt.step()
            with torch.no_grad():
                life = C.clause_errors(v); Xs, _ = S.TEST['soup']; Ys = ca_step(Xs, 'seeds'); _, x = v(S.tt(Xs), return_x=True)
                p2 = (torch.einsum('bkhw,k->bhw', torch.einsum('dk,bdhw->bkhw', U, x), w2) + b2 > 0).cpu().numpy(); act = S.ACTIVE['soup']
                seeds_err = 100 * float((p2 != Ys)[act].mean()); born2 = (Xs == 0) & (S.nbrs(Xs) == 2); seeds_birth = 100 * float((p2 != Ys)[born2].mean())
            out[f'{name}_{seed}'] = dict(life=life, seeds_err_active=seeds_err, seeds_birth_err=seeds_birth)
            print(f'second rule in {name:9s} seed {seed}: Life error % ' + ' '.join(f'{c} {life[c]:5.2f}' for c in CL) + f'   | Seeds error % (active cells) {seeds_err:5.2f}, on its births {seeds_birth:5.2f}', flush=True)
    return out


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'forget':
        json.dump(dict(no_rehearsal=spare(rehearse=False, steps=int(__import__('os').environ.get('STEPS', '600')))), open('results/eigen_combine_forget.json', 'w'), indent=1)
    else:
        res = dict(transplant=transplant(), spare_room=spare())
        json.dump(res, open('results/eigen_combine.json', 'w'), indent=1)
