"""Eigen-decomposition of the mushroom-body schools (owner, 2026-12-05: "The eigen decomposition could be useful here").
  python mb_eigen.py   -> results/mb_eigen.json
1. Memory map: when dopamine arrives, all plastic weights w (compartments x Kenyon cells) go to w_new = step(w). Its Jacobian dw_new/dw is a matrix;
   its eigenvalues on the synapses of the odour being trained say how much of the old memory survives along each direction (1 = kept and added
   to, 0 = overwritten, < 0 = flipped). Measured at (a) learning a new odour (t = 1 of the episode) and (b) the first reversal trial, averaged over
   100 reversal episodes (K = 4).
2. Waist spectrum (pair and hour): compartment outputs v (n numbers per trial) on the test trials of 2000 episodes; eigenvalues of their
   covariance; participation ratio PR = (sum l)^2 / sum l^2 = the number of compartment directions actually used; share of the behaviour
   read-out carried by the top direction.
Single-output rules (mbschool.py Rule) are loaded into the same code as one compartment with gate +1 and read-out +1."""
import glob, json, os
import numpy as np, torch
from mbschool import HERE, kc_layer, kc, episodes
from mb2 import Comp

torch.set_grad_enabled(True)


def load(f):
    sd = torch.load(f, map_location='cpu'); kind = sd['kind']
    if kind == 'rule':
        m = Comp('pair'); m.dg = torch.tensor([1.0]); m.ro = torch.tensor([1.0]); m.load_state_dict(sd['state'], strict=False)
    else: m = Comp(kind); m.load_state_dict(sd['state'])
    return m.eval()


def step(m, w, k, d):
    n = w.shape[0]; kk = k[None].expand(n, -1); v = (w * kk).sum(1) * m.gain; dd = d * m.dg
    f = torch.stack([kk, w, dd[:, None].expand_as(kk), v[:, None].expand_as(kk), dd[:, None] * kk], 2)
    return (1 - torch.sigmoid(m.decay)) * w + m.net(f)[..., 0]


def memory_map(m, n_ep=100, K=4):
    J = kc_layer(200).cpu(); X, D, Y, S = episodes(n_ep, K, reversal=True, gen=torch.Generator().manual_seed(77)); X, D = X.cpu(), D.cpu()
    res = {'new_odour': [], 'reversal': []}; jump = {'new_odour': [], 'reversal': []}; nc = m.dg.shape[0]
    for b in range(n_ep):
        w = torch.zeros(nc, 200)
        for t in range(X.shape[1]):
            k = kc(J, X[b, t:t + 1])[0]; d = D[b, t]
            if t in (1, 3 * K) and d != 0:
                act = k.bool().repeat(nc)                                                    # the synapses of the odour being trained, all compartments
                w0 = w.reshape(-1).detach()
                def f_act(wa):                                                               # only the active synapses vary (the rest stay at w)
                    full = w0.clone(); full[act] = wa; return step(m, full.view(nc, 200), k, d).reshape(-1)[act]
                Jm = torch.autograd.functional.jacobian(f_act, w0[act], vectorize=True)
                ev = torch.linalg.eigvals(Jm).real.numpy()
                key = 'new_odour' if t == 1 else 'reversal'; res[key].append(np.sort(ev))
                with torch.no_grad():                                                        # the push itself, along the dopamine's sign, per active synapse
                    sg = (d * m.dg)[:, None].expand(nc, 200).reshape(-1)[act].sign(); wn = step(m, w, k, d).reshape(-1)[act]; wo = w.reshape(-1)[act]
                    jump[key].append((float(((wn - wo) * sg).mean()), float((wo * sg).mean())))
            with torch.no_grad():
                if d != 0: w = step(m, w, k, d)
    out = {}
    for key, L in res.items():
        E = np.concatenate(L); out[key] = dict(median=float(np.median(E)), p10=float(np.percentile(E, 10)), p90=float(np.percentile(E, 90)),
                                               top_mean=float(np.mean([e[-1] for e in L])), bottom_mean=float(np.mean([e[0] for e in L])), n_eps=len(L),
                                               push=float(np.mean([j[0] for j in jump[key]])), old_weight_along_dopamine=float(np.mean([j[1] for j in jump[key]])))
    return out


@torch.no_grad()
def waist(m, n=2000, K=4):
    J = kc_layer(200).cpu(); X, D, Y, S = episodes(n, K, reversal=True, gen=torch.Generator().manual_seed(78)); X, D, Y, S = X.cpu(), D.cpu(), Y.cpu(), S.cpu()
    nc = m.dg.shape[0]; w = torch.zeros(n, nc, 200); V = []
    for t in range(X.shape[1]):
        k = kc(J, X[:, t])[:, None, :].expand(n, nc, -1); v = (w * k).sum(2) * m.gain; V.append(v); d = D[:, t:t + 1] * m.dg
        f = torch.stack([k, w, d[..., None].expand_as(k), v[..., None].expand_as(k), d[..., None] * k], 3)
        w = (1 - torch.sigmoid(m.decay)) * w + m.net(f)[..., 0] * (D[:, t] != 0).float()[:, None, None]
    V = torch.stack(V, 1)[S > 0].numpy(); C = np.cov(V.T); l, U = np.linalg.eigh(C); l, U = l[::-1], U[:, ::-1]
    ro = m.ro.detach().numpy(); share = (U.T @ ro) ** 2 * l; share = share / share.sum()
    return dict(eigenvalues=[round(float(x), 4) for x in l], participation_ratio=float(l.sum() ** 2 / (l ** 2).sum()),
                behaviour_share_top=float(share[0]), behaviour_share_top2=float(share[:2].sum()),
                gates=[round(float(x), 3) for x in m.dg], readout=[round(float(x), 3) for x in m.ro])


if __name__ == '__main__':
    out = {}
    for f in sorted(glob.glob(f'{HERE}/runs/mb_*_[0-9].pt')):
        name = os.path.basename(f)[:-3]
        if 'gru' in name: continue
        m = load(f); r = dict(memory_map=memory_map(m))
        if m.dg.shape[0] > 1: r['waist'] = waist(m)
        out[name] = r; mm = r['memory_map']
        line = f"{name:16s} memory eigenvalues  new odour: median {mm['new_odour']['median']:+.2f}  |  reversal: median {mm['reversal']['median']:+.2f} (smallest {mm['reversal']['bottom_mean']:+.2f})  |  push new {mm['new_odour']['push']:+.2f}, at reversal {mm['reversal']['push']:+.2f} against old {mm['reversal']['old_weight_along_dopamine']:+.2f}"
        if 'waist' in r: wv = r['waist']; line += f"  |  waist PR {wv['participation_ratio']:.2f}, top direction carries {wv['behaviour_share_top']:.0%} of behaviour, gates {wv['gates']}"
        print(line, flush=True)
    json.dump(out, open(f'{HERE}/results/mb_eigen.json', 'w'), indent=1)
