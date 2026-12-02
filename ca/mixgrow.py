"""Mixing family volumes with pruning and growing; read-out-only healing; the neighbour counter as a part; banded volumes.
Run from this folder:  REP=0 DEV=cuda python mixgrow.py     (REP=r uses parents with seeds 10r+0..4, banded seed 10r+5)
  STEPS (default 600): training steps for every heal/grow; TOL (default 0.25): pruning tolerance in points of error.

PRUNE: greedily switch off the layer whose loss hurts the parent's own family least (on a validation set, not the test
  set), until the error would rise by more than TOL. Then trim the volume to the band from the lowest to the highest
  kept layer; dropped layers inside the band become empty (all-zero) layers.
MIX:   pruned bands side by side in depth (still, osc, ship), seams cut, as in spatial.overlay.
GROW:  G fresh layers inserted at each seam, wired to both neighbours. They start with zero read-out weight and the
  parents' links into them start at zero, so the mix computes exactly what it did before growth. Training then
  updates only the new layers, the seam links, and every layer's bias plus the read-out; the parents' wiring stays frozen.
  Control 'iso': the same new layers, but cut off from their neighbours (they only see the board).
HEAL modes: 'heal' = biases + read-out (as in sparith.py); 'readout' = read-out weights only (pure linear mixing).
All scores: % wrong on active cells (see spatial.score). Writes results/mixgrow_rep<r>_tol<TOL>.json (never overwrites). Needs runs/sp_counter_<10r+6>.pt (python spatial.py counter <seed>)."""
import json, os, time
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
from ca import Vol
torch.set_num_threads(1)
REP = int(os.environ.get('REP', '0')); STEPS = int(os.environ.get('STEPS', '600')); TOL = float(os.environ.get('TOL', '0.25'))
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']; F3 = ['still', 'osc', 'ship']
KEYS = ['down', 'self_', 'up', 'b', 'win', 'wo']
P = {f: torch.load(f'runs/sp_{f}_{10 * REP + i}.pt') for i, f in enumerate(FAMS)}
BANDED = f'runs/sp_banded_{10 * REP + 5}.pt'
VAL = {f: S.data(f, 256, np.random.default_rng(700 + i)) for i, f in enumerate(FAMS)}   # for pruning decisions only
VACT = {f: (X == 1) | (S.nbrs(X) > 0) for f, (X, Y) in VAL.items()}
OUT = dict(rep=REP, steps=STEPS, tol=TOL, prune={}, mix={}, banded=None)
t0 = time.time()
fmt = lambda s: ' '.join(f"{k} {v:6.2f}" for k, v in s['act'].items())


@torch.no_grad()
def val_err(v, f):
    X, Y = VAL[f]; Pr = (v(S.tt(X)) > 0).cpu().numpy()
    return 100 * float((Pr != Y)[VACT[f]].mean())


# ---------- the neighbour counter, converted exactly from ca.Vol (8 layers, tridiagonal links) to the layer format
def counter_params():
    sd = torch.load('runs/counter_0.pt'); K = sd['K'] * sd['band']; D = K.shape[0]
    return {'self_': torch.stack([K[d, d] for d in range(D)]),
            'down': torch.stack([K[d, d - 1] if d > 0 else torch.zeros(3, 3) for d in range(D)]),
            'up': torch.stack([K[d, d + 1] if d < D - 1 else torch.zeros(3, 3) for d in range(D)]),
            'b': sd['b'][:, 0, 0].clone(), 'win': torch.cat([sd['win'], torch.zeros(D - 1)]),
            'wo': torch.zeros(D), 'bo': torch.zeros(1)}   # the counter's own wo was never trained (it had a separate head)


# ---------- pruning
@torch.no_grad()
def prune(Pp, f, tol=TOL):
    v = S.build(Pp); D = v.D; base = val_err(v, f); alive = list(range(D)); err = base
    while len(alive) > 1:
        best = None
        for d in alive:
            v.mask[d] = 0; e = val_err(v, f); v.mask[d] = 1
            if best is None or e < best[0]: best = (e, d)
        if best[0] > base + tol: break
        err = best[0]; v.mask[best[1]] = 0; alive.remove(best[1])
    keep = sorted(alive); lo, hi = keep[0], keep[-1]
    Q = {k: Pp[k][lo:hi + 1].clone() for k in KEYS} | {'bo': Pp['bo'].clone()}
    for d in range(lo, hi + 1):
        if d not in keep:
            for k in KEYS: Q[k][d - lo] = 0
    Q['down'][0] = 0; Q['up'][-1] = 0
    chk = val_err(S.build(Q), f); assert abs(chk - err) < 1e-6, (chk, err)   # trimmed band == masked volume
    return Q, dict(val_before=round(base, 3), val_after=round(err, 3), kept=[k + 1 for k in keep], band=[lo + 1, hi + 1],
                   n_kept=len(keep), band_len=hi - lo + 1)


# ---------- composing with growth
def compose(slabs, G=0, connect=True, seed=0):
    """slabs: list of param dicts placed bottom to top. G new layers at each seam. Returns params and a dict of
    gradient masks for the growth (new rows; seam links if connected)."""
    C = {k: v.clone() for k, v in slabs[0].items()}; new_rows, seams = [], []
    for Q in slabs[1:]:
        top = C['b'].shape[0] - 1; off = top + 1 + G
        C = S.overlay(C, Q, off)
        new_rows += list(range(top + 1, off)); seams.append((top, off))
    M = {k: torch.zeros_like(v) for k, v in C.items()}
    g = torch.Generator().manual_seed(1000 + seed)
    for r in new_rows:
        for k in ['down', 'self_', 'up']: C[k][r] = torch.randn(3, 3, generator=g) * 0.3
        C['b'][r] = torch.randn((), generator=g) * 0.1; C['win'][r] = torch.randn((), generator=g); C['wo'][r] = 0
        for k in KEYS: M[k][r] = 1
    if G > 0:
        for top, off in seams:
            if connect:   # parents' links facing the new block: start at 0, trainable
                M['up'][top] = 1; M['down'][off] = 1
            else:         # new block sees only the board
                C['down'][top + 1] = 0; M['down'][top + 1] = 0; C['up'][off - 1] = 0; M['up'][off - 1] = 0
    return C, M


def fit(C, M=None, mode='heal', data='mixed', steps=STEPS, seed=0, checks=()):
    """Train the entries allowed by mode (+ growth mask M). mode: heal (b, wo, bo), readout (wo, bo), all (everything).
    checks: step counts at which to score the volume; the scores are left in v.checks (step -> spatial.score 'both')."""
    v = S.build(C); masks = {}
    for n, p in v.named_parameters():
        m = torch.ones_like(p) if (mode == 'all' or n in ('wo', 'bo') or (mode == 'heal' and n == 'b')) else torch.zeros_like(p)
        if M is not None and n in M: m = torch.maximum(m, M[n].to(p.device))
        masks[n] = m; p.requires_grad_(bool(m.any()))
    params = [p for p in v.parameters() if p.requires_grad]
    opt = torch.optim.Adam(params, 3e-3); rng = np.random.default_rng(seed); v.checks = {}
    for it in range(steps):
        X, Y = S.data(data, 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y))
        opt.zero_grad(); loss.backward()
        for n, p in v.named_parameters():
            if p.grad is not None: p.grad *= masks[n]
        opt.step()
        if it + 1 in checks: v.checks[it + 1] = S.score(v, 'both')
    ntrain = int(sum(m.sum().item() for m in masks.values()))
    return v, ntrain


def run(name, C, M=None, mode='heal', data='mixed'):
    v, ntrain = fit(C, M, mode, data); s = S.score(v, 'both')
    OUT['mix'][name] = dict(score=s, layers=v.D, trained_params=ntrain, heal_data=data, mode=mode)
    print(f'  {name:38s} D={v.D:2d} trained={ntrain:5d} |', fmt(s), f'| {time.time() - t0:5.0f}s', flush=True)


if __name__ == '__main__':
    print(f'== rep {REP}: steps {STEPS}, prune tolerance {TOL} points; % wrong on active cells')
    # 1. prune every parent on its own family
    print('== pruning (validation error on own family; kept layers, 1-based)')
    PR = {}
    for f in FAMS:
        PR[f], info = prune(P[f], f); s = S.score(S.build(PR[f]), 'both'); info['test_after'] = s; info['test_before'] = S.score(S.build(P[f]), 'both')
        OUT['prune'][f] = info
        print(f"  {f:6s} kept {info['n_kept']:2d}/16 layers {info['kept']} (band {info['band']}, length {info['band_len']}); "
              f"val {info['val_before']:.2f} -> {info['val_after']:.2f}; test own family {info['test_before']['act'][f]:.2f} -> {s['act'][f]:.2f}", flush=True)

    full = [P[f] for f in F3]; pruned = [PR[f] for f in F3]; CNT8 = counter_params()
    CT = {k: v for k, v in torch.load(f'runs/sp_counter_{10 * REP + 6}.pt').items() if not k.startswith('head')}   # 16-layer counter tool

    # 2. mixing conditions, all trained on mixed scenes
    print('== mixing (trained on mixed scenes)')
    run('full|heal', compose(full)[0])
    run('full|readout', compose(full)[0], mode='readout')
    run('pruned|heal', compose(pruned)[0])
    run('pruned|readout', compose(pruned)[0], mode='readout')
    run('pruned+grow2|heal', *compose(pruned, G=2))
    run('pruned+grow2 isolated|heal', *compose(pruned, G=2, connect=False))
    run('pruned+grow4|heal', *compose(pruned, G=4))
    run('fresh 8 layers alone|all', S.params(S.Layers(8, 1000 + REP)), mode='all')
    run('mixed parent pruned|heal', PR['mixed'])

    # 3. toolbox: the parts with a read-out trained on random soups. Are they enough for the full rule?
    print('== toolbox (trained on random soups)')
    OUT['mix']['soup parent (no training)'] = dict(score=S.score(S.build(P['soup']), 'both'), layers=16, trained_params=0)
    OUT['mix']['soup parent pruned (no training)'] = dict(score=S.score(S.build(PR['soup']), 'both'), layers=PR['soup']['b'].shape[0], trained_params=0)
    run('families|readout@soup', compose(full)[0], mode='readout', data='soup')
    run('families pruned|readout@soup', compose(pruned)[0], mode='readout', data='soup')
    run('families+counter|readout@soup', compose(full + [CT])[0], mode='readout', data='soup')
    run('families pruned+counter|readout@soup', compose(pruned + [CT])[0], mode='readout', data='soup')
    run('families pruned+counter|heal@soup', compose(pruned + [CT])[0], data='soup')
    run('families pruned+counter+grow2|heal@soup', *compose(pruned + [CT], G=2), data='soup')
    run('families pruned+grow2|heal@soup', *compose(pruned, G=2), data='soup')
    run('counter alone|readout@soup', CT, mode='readout', data='soup')
    run('counter alone|heal@soup', CT, data='soup')
    run('old 8-layer counter alone|readout@soup', CNT8, mode='readout', data='soup')
    run('fresh 8 layers alone|all@soup', S.params(S.Layers(8, 1000 + REP)), mode='all', data='soup')

    # 3b. the harder toolbox test: read-out trained on mixed scenes only (never a crowded cell), tested on soups.
    # A fresh volume learns Life from soups in 600 steps, so the test that matters is whether a tool lets the rule
    # generalise to neighbourhoods the training data never showed.
    print('== toolbox, trained on mixed scenes only (no crowded cells), tested on soups')
    run('counter alone|readout@mixed', CT, mode='readout')
    run('counter alone|heal@mixed', CT)
    run('families+counter|readout@mixed', compose(full + [CT])[0], mode='readout')
    run('families pruned+counter|heal@mixed', compose(pruned + [CT])[0])
    run('families pruned+counter+grow2|heal@mixed', *compose(pruned + [CT], G=2))

    # 4. banded volume: are bands separable tools?
    if os.path.exists(BANDED):
        print('== banded volume (each family trained in its own band: still 1-4, osc 5-10, ship 11-16)')
        B = torch.load(BANDED); v = S.build(B); base = S.score(v, 'both'); res = dict(seed=10 * REP + 5, score=base, delete={}, alone={})
        print('  intact          ', fmt(base))
        for f, band in S.BANDS.items():
            v.mask[:] = 1; v.mask[band] = 0; s = S.score(v, 'both'); res['delete'][f] = s
            print(f'  {f:5s} band off  ', fmt(s))
            v.mask[:] = 0; v.mask[band] = 1; s = S.score(v, 'both'); res['alone'][f] = s
            print(f'  {f:5s} band alone', fmt(s))
        v.mask[:] = 1
        res['profile'] = S.ablation_profile(v).round(3).tolist()
        pr = np.maximum(np.array(res['profile']), 0)
        res['corr_osc_ship'] = float(np.corrcoef(pr[:, 1], pr[:, 2])[0, 1])
        print(f"  per-layer profiles: corr(osc, ship) over depth = {res['corr_osc_ship']:.2f} (joint mixed volumes: 0.97-0.99)")
        OUT['banded'] = res

    os.makedirs('results', exist_ok=True)
    path = f'results/mixgrow_rep{REP}_tol{TOL}.json'; n = 1
    while os.path.exists(path): path = f'results/mixgrow_rep{REP}_tol{TOL}_{n}.json'; n += 1
    json.dump(OUT, open(path, 'w')); print('wrote', path, f'({time.time() - t0:.0f}s)')
