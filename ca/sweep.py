"""Fine offset sweep (the moire question): are particular offsets repeatably good or bad across replicates?
Run from this folder:  REP=0 DEV=cuda python sweep.py
For pairs still+osc, still+ship, osc+ship and offsets 0..16 in steps of 1: raw, and read-out-only healed
(wo, bo; 300 steps, mixed scenes, heal seed 0). Control at offset 0: overlapping parameters AVERAGED instead of added.
Writes results/sweep_rep<r>.json (never overwrites)."""
import json, os, time
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(1)
REP = int(os.environ.get('REP', '0')); STEPS = int(os.environ.get('STEPS', '300'))
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']; KEYS = ['down', 'self_', 'up', 'b', 'win', 'wo']
P = {f: torch.load(f'runs/sp_{f}_{10 * REP + i}.pt') for i, f in enumerate(FAMS)}
t0 = time.time()


def readout_heal(C, steps=STEPS, seed=0):
    v = S.build(C)
    for n, p in v.named_parameters(): p.requires_grad_(n in ('wo', 'bo'))
    opt = torch.optim.Adam([v.wo, v.bo], 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = S.data('mixed', 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y)); opt.zero_grad(); loss.backward(); opt.step()
    return v


def averaged(A, B):
    """Offset-0 superposition with the overlapping parameters averaged (0.5 A + 0.5 B) instead of added."""
    C = {k: 0.5 * (A[k] + B[k]) for k in KEYS} | {'bo': 0.5 * (A['bo'] + B['bo'])}
    C['down'][0] = 0; C['up'][-1] = 0
    return C


OUT = dict(rep=REP, steps=STEPS, sweep={}, averaged0={})
for a, b in [('still', 'osc'), ('still', 'ship'), ('osc', 'ship')]:
    for k in range(17):
        C = S.overlay(P[a], P[b], k)
        r = dict(raw=S.score(S.build(C), 'act'), readout=S.score(readout_heal(C), 'act'))
        OUT['sweep'][f'{a}+{b}@{k}'] = r
        print(f"{a}+{b} @{k:2d}  raw mixed {r['raw']['mixed']:6.2f}  readout-healed mixed {r['readout']['mixed']:6.2f}  ({time.time() - t0:.0f}s)", flush=True)
    C = averaged(P[a], P[b])
    r = dict(raw=S.score(S.build(C), 'act'), readout=S.score(readout_heal(C), 'act')); OUT['averaged0'][f'{a}+{b}'] = r
    print(f"{a}+{b} averaged@0  raw mixed {r['raw']['mixed']:6.2f}  readout-healed mixed {r['readout']['mixed']:6.2f}", flush=True)

os.makedirs('results', exist_ok=True)
path = f'results/sweep_rep{REP}.json'; n = 1
while os.path.exists(path): path = f'results/sweep_rep{REP}_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path)
