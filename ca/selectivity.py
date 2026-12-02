"""Selectivity of deleting a group of layers: SI = (largest family rise - smallest) / (sum of rises), families still/osc/ship,
rises in % wrong on active cells over the intact volume (negative rises clipped to 0). SI = 0: all families hurt equally;
SI = 1: only one family hurt. Compared with deleting the same number of random layers (50 draws).
Groups: the k-means clusters of each jointly trained mixed volume (from results/sparith_rep<r>.json), and the three
bands and k-means clusters of each banded volume. No training. Run from this folder:  python selectivity.py"""
import json, os
import numpy as np, torch
import spatial as S
torch.set_num_threads(1)
F3 = ['still', 'osc', 'ship']


def si(base, s):
    r = np.maximum(np.array([s[f] - base[f] for f in F3]), 0)
    return float((r.max() - r.min()) / r.sum()) if r.sum() > 0.5 else float('nan'), r.round(2).tolist()   # nan: <0.5 points total


@torch.no_grad()
def group_si(v, layers, rng, ndraw=50):
    base = S.score(v, 'act')
    v.mask[:] = 1; v.mask[layers] = 0; s, rises = si(base, S.score(v, 'act'))
    ctrl = []
    for _ in range(ndraw):
        v.mask[:] = 1; v.mask[rng.choice(v.D, len(layers), replace=False).tolist()] = 0; ctrl.append(si(base, S.score(v, 'act'))[0])
    v.mask[:] = 1; ctrl = np.array(ctrl); ctrl = ctrl[~np.isnan(ctrl)]
    return dict(layers=[l + 1 for l in layers], rises=rises, si=s, ctrl_median=float(np.median(ctrl)),
                ctrl_p95=float(np.percentile(ctrl, 95)), frac_ctrl_above=float((ctrl >= s).mean()) if s == s else None)


def kmeans(Xp, k=4, seed=0, restarts=20):
    best = None
    for rs in range(restarts):
        rng = np.random.default_rng(seed + rs); C = Xp[rng.choice(len(Xp), k, replace=False)]
        for _ in range(50):
            lab = ((Xp[:, None] - C[None]) ** 2).sum(-1).argmin(1)
            C = np.array([Xp[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        inertia = ((Xp - C[lab]) ** 2).sum()
        if best is None or inertia < best[0]: best = (inertia, lab)
    return best[1]


OUT = {}; rng = np.random.default_rng(0)
for r in range(3):
    sp = json.load(open(f'results/sparith_rep{r}.json')); lab = np.array(sp['mixed_clusters'])
    v = S.build(torch.load(f'runs/sp_mixed_{10 * r + 3}.pt'))
    OUT[f'mixed_rep{r}'] = {'ABCD'[j]: group_si(v, np.where(lab == j)[0].tolist(), rng) for j in range(4) if (lab == j).any()}
    bpath = f'runs/sp_banded_{10 * r + 5}.pt'
    if os.path.exists(bpath):
        v = S.build(torch.load(bpath)); res = {f'band {f}': group_si(v, L, rng) for f, L in S.BANDS.items()}
        pr = S.ablation_profile(v); lb = kmeans(np.log1p(np.maximum(pr, 0)))
        res |= {'cluster ' + 'ABCD'[j]: group_si(v, np.where(lb == j)[0].tolist(), rng) for j in range(4) if (lb == j).any()}
        OUT[f'banded_rep{r}'] = res
for name, groups in OUT.items():
    print(name)
    for g, d in groups.items():
        print(f"  {g:10s} layers {str(d['layers']):32s} rises still/osc/ship {d['rises']}  SI {d['si']:.2f}  "
              f"random same size: median {d['ctrl_median']:.2f}, 95th pct {d['ctrl_p95']:.2f}, share >= this {d['frac_ctrl_above']}")
os.makedirs('results', exist_ok=True)
path = 'results/selectivity.json'; n = 1
while os.path.exists(path): path = f'results/selectivity_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path)
