"""Analyse spatial arithmetic between the trained layered volumes.
Run from this folder:  REP=0 python sparith.py      (REP=r uses parents with seeds 10*r + 0..4; DEV=cuda optional)
Every score is reported two ways: 'cell' = % wrong over all cells, 'act' = % wrong over active cells (alive or with a
live neighbour). 'act' is the informative one; see spatial.baselines() for trivial predictors.
Writes results/sparith_rep<r>.json (adds a suffix rather than overwrite)."""
import json, os
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(1)
REP = int(os.environ.get('REP', '0'))
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']
P = {f: torch.load(f'runs/sp_{f}_{10 * REP + i}.pt') for i, f in enumerate(FAMS)}
OUT = dict(rep=REP, seeds={f: 10 * REP + i for i, f in enumerate(FAMS)}, baselines=S.baselines())
fmt = lambda s: ' '.join(f"{k} {v:6.2f}" for k, v in s['act'].items())
ev = lambda C: S.score(S.build(C) if isinstance(C, dict) else C, 'both')


HEAL = int(os.environ.get('HEAL', '300'))   # healing steps


def heal(Pp, steps=HEAL, seed=0):
    """Light healing: retrain only biases and read-out on mixed scenes; the wiring stays as assembled."""
    v = S.build(Pp)
    for n, p in v.named_parameters(): p.requires_grad_(n in ('b', 'wo', 'bo'))
    opt = torch.optim.Adam([p for p in v.parameters() if p.requires_grad], 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = S.data('mixed', 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y))
        opt.zero_grad(); loss.backward(); opt.step()
    return v


def both(C): return dict(raw=ev(C), healed=ev(heal(C)))


print(f'== rep {REP}; all numbers below are % wrong on ACTIVE cells')
print('   baselines  all dead:', ' '.join(f"{k} {v:6.2f}" for k, v in OUT['baselines']['all_dead:act'].items()))
print('            copy input:', ' '.join(f"{k} {v:6.2f}" for k, v in OUT['baselines']['copy_input:act'].items()))

# 1. parents
print('== parents'); OUT['parents'] = {}
for f, p in P.items():
    s = ev(p); OUT['parents'][f] = s; print(f'{f:6s}', fmt(s))

# sanity checks
print('== sanity checks'); OUT['sanity'] = {}
own = {f: OUT['parents'][f]['act'][f] for f in ['still', 'osc', 'ship']}
others = {f: [OUT['parents'][g]['act'][f] for g in ['still', 'osc', 'ship'] if g != f] for f in own}
OUT['sanity']['own_family_best'] = {f: bool(own[f] <= min(others[f])) for f in own}
print('  each family parent best on its own family (vs the other two family parents):', OUT['sanity']['own_family_best'])
d = max(float((ev(S.overlay(P[f], P[f], 16))['act'][g] - OUT['parents'][f]['act'][g])) for f in FAMS for g in FAMS)
OUT['sanity']['self_side_by_side_max_change'] = d; print(f'  volume + itself side by side vs volume: max change {d:.3f} points (expect 0)')
v = S.build(P['mixed']); v.mask[:] = 0; s = ev(v); v.mask[:] = 1
OUT['sanity']['all_off_equals_all_dead'] = bool(s['act'] == OUT['baselines']['all_dead:act'])
OUT['sanity']['all_off'] = s; print('  all layers off:', fmt(s), '(all-dead baseline)' if s['act'] == OUT['baselines']['all_dead:act'] else '(NOT all-dead)')

# 2. layer roles: error rise (active cells) in still/osc/ship when one layer is switched off
OUT['profiles'] = {}
for f in ['mixed', 'still', 'osc', 'ship']:
    OUT['profiles'][f] = S.ablation_profile(S.build(P[f])).round(3).tolist()
print('== layer roles in the mixed volume (rise in % wrong when the layer is off: still osc ship)')
for dd, r in enumerate(OUT['profiles']['mixed']): print(f'  layer {dd + 1:2d}', ' '.join(f'{x:6.2f}' for x in r))


def kmeans(Xp, k, seed=0, restarts=20):
    best = None
    for rs in range(restarts):
        rng = np.random.default_rng(seed + rs); C = Xp[rng.choice(len(Xp), k, replace=False)]
        for _ in range(50):
            lab = ((Xp[:, None] - C[None]) ** 2).sum(-1).argmin(1)
            C = np.array([Xp[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        inertia = ((Xp - C[lab]) ** 2).sum()
        if best is None or inertia < best[0]: best = (inertia, lab)
    return best[1]


def runs(lab):
    """Number of contiguous depth runs per cluster (1 = the cluster is one contiguous block)."""
    return {int(j): int(sum(1 for i in range(len(lab)) if lab[i] == j and (i == 0 or lab[i - 1] != j))) for j in np.unique(lab)}


pm = np.array(OUT['profiles']['mixed']); lab = kmeans(np.log1p(np.maximum(pm, 0)), 4)
OUT['mixed_clusters'] = lab.tolist(); OUT['mixed_cluster_runs'] = runs(lab)
# chance contiguity: same cluster sizes, random depth order
rng = np.random.default_rng(0); OUT['random_order_runs_mean'] = float(np.mean([sum(runs(rng.permutation(lab)).values()) for _ in range(1000)]))
print('  clusters by depth:', ''.join('ABCD'[l] for l in lab), '| runs per cluster', OUT['mixed_cluster_runs'],
      f"| total {sum(OUT['mixed_cluster_runs'].values())} vs {OUT['random_order_runs_mean']:.1f} for random order")

# 3. delete each cluster of the mixed volume; control: delete the same number of random layers (10 draws, median)
print('== deleting one cluster from the mixed volume (control: same number of random layers, median of 10)')
OUT['delete'] = {}; v = S.build(P['mixed'])
for j in range(4):
    if not (lab == j).any(): continue
    v.mask[:] = 1; v.mask[torch.tensor(lab == j, device=v.mask.device)] = 0; s = ev(v)
    n = int((lab == j).sum()); ctrl = []
    for r in range(10):
        v.mask[:] = 1; v.mask[torch.tensor(rng.choice(16, n, replace=False), device=v.mask.device)] = 0; ctrl.append(ev(v)['act'])
    ctrl = {f: float(np.median([c[f] for c in ctrl])) for f in FAMS}
    name = 'ABCD'[j] + f' (layers {[int(i) + 1 for i in np.where(lab == j)[0]]})'
    OUT['delete'][name] = dict(score=s, random_same_size_act=ctrl)
    print(' ', name); print('     cluster off:', fmt(s)); print('     random off: ', ' '.join(f"{k} {x:6.2f}" for k, x in ctrl.items()))
v.mask[:] = 1

# controls for healing: a single parent healed the same way (an overlay must beat this to count as composition)
print('== single parents healed on mixed scenes (controls)')
OUT['heal_single'] = {}
for f in ['still', 'osc', 'ship']:
    s = ev(heal(P[f])); OUT['heal_single'][f] = s; print(f'  {f:6s} healed', fmt(s))

# 4. overlay with an offset
print('== overlay: B placed k layers above A (k=0 full superposition, k=16 side by side)')
OUT['overlay'] = {}
for a, b in [('still', 'osc'), ('still', 'ship'), ('osc', 'ship')]:
    for k in [0, 2, 4, 8, 12, 16]:
        r = both(S.overlay(P[a], P[b], k)); OUT['overlay'][f'{a}+{b}@{k}'] = r
        print(f'  {a}+{b} @{k:2d}  raw:', fmt(r['raw'])); print(f'  {"":15s}heal:', fmt(r['healed']))

C = S.overlay(S.overlay(P['still'], P['osc'], 16), P['ship'], 32)
OUT['overlay']['all3@side'] = both(C)
print('  still|osc|ship side by side  raw:', fmt(OUT['overlay']['all3@side']['raw']))
print('                              heal:', fmt(OUT['overlay']['all3@side']['healed']))
C = S.overlay(S.overlay(P['still'], P['osc'], 0), P['ship'], 0)
OUT['overlay']['all3@0'] = both(C)
print('  still+osc+ship superposed    raw:', fmt(OUT['overlay']['all3@0']['raw']))
print('                              heal:', fmt(OUT['overlay']['all3@0']['healed']))

# 5. cut and paste: the most family-specific contiguous 4-layer segment of src pasted into dst
print('== cut and paste')
OUT['paste'] = {}


def best_segment(pr, col, w=4):
    sc = [pr[i:i + w, col].sum() - 0.5 * np.delete(pr[i:i + w], col, 1).sum() for i in range(len(pr) - w + 1)]
    return int(np.argmax(sc))


KEYS = ['down', 'self_', 'up', 'b', 'win', 'wo']
for src, dst, col in [('still', 'osc', 0), ('ship', 'osc', 2), ('osc', 'still', 1)]:
    i = best_segment(np.array(OUT['profiles'][src]), col)
    seg = {k: P[src][k][i:i + 4].clone() for k in KEYS} | {'bo': torch.zeros(1)}
    seg['down'][0] = 0; seg['up'][-1] = 0       # the segment is cut loose from its old neighbours
    for mode in ['replace top 4', 'stack on top']:
        D = P[dst]
        if mode == 'replace top 4':
            C = {k: torch.cat([D[k][:12], seg[k]]) for k in KEYS} | {'bo': D['bo'].clone()}
            C['up'][11] = 0
        else:
            C = S.overlay(D, seg, 16)
        r = both(C); OUT['paste'][f'{src}[{i + 1}-{i + 4}] -> {dst}, {mode}'] = r
        print(f'  {src} layers {i + 1}-{i + 4} -> {dst}, {mode}:  raw', fmt(r['raw'])); print(f'  {"":44s}heal', fmt(r['healed']))

os.makedirs('results', exist_ok=True)
path = f'results/sparith_rep{REP}.json'; n = 1
while os.path.exists(path): path = f'results/sparith_rep{REP}_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path)
