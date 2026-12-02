"""Audit controls for the side-by-side composition claim (no parent is retrained; only heals).
Run from this folder:  DEV=cuda python audit_controls.py   -> results/audit_controls.json
For each replicate r (parents with seeds 10r+0..4), all healed like sparith.py (biases + read-out, mixed scenes):
  A. capacity control: is osc|ship better than 32 layers that hold only ONE family's skill?
       osc|ship (cross-family)  vs  f|f' (same family, parent from the next replicate)  vs  f|random-init volume
  B. heal-seed noise: osc|ship and ship alone, heal seeds 0, 1, 2 (sparith.py used seed 0 only)
  C. heal length: still|osc|ship (48 layers) and ship alone at 300 vs 1000 steps
Seed 0 / 300 steps cases repeat numbers already in results/sparith_rep<r>.json, as a reproducibility check."""
import json, os
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(1)
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']
P = {(f, r): torch.load(f'runs/sp_{f}_{10 * r + i}.pt') for r in range(3) for i, f in enumerate(FAMS)}


def heal(Pp, steps=300, seed=0):
    v = S.build(Pp)
    for n, p in v.named_parameters(): p.requires_grad_(n in ('b', 'wo', 'bo'))
    opt = torch.optim.Adam([p for p in v.parameters() if p.requires_grad], 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = S.data('mixed', 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y))
        opt.zero_grad(); loss.backward(); opt.step()
    return S.score(v, 'act')


OUT = {}
def rec(key, s):
    OUT[key] = s; print(f'{key:44s}', ' '.join(f'{k} {x:6.2f}' for k, x in s.items()), flush=True)
    json.dump(OUT, open('results/audit_controls.json', 'w'))


assert not os.path.exists('results/audit_controls.json'), 'never overwrite results'
for r in range(3):
    r2 = (r + 1) % 3; rnd = S.params(S.Layers(16, seed=100 + r))
    side = lambda A, B: S.overlay(A, B, 16)
    for hs in (0, 1, 2):
        rec(f'rep{r} osc|ship heal_seed{hs}', heal(side(P['osc', r], P['ship', r]), seed=hs))
        rec(f'rep{r} ship alone heal_seed{hs}', heal(P['ship', r], seed=hs))
        rec(f'rep{r} osc alone heal_seed{hs}', heal(P['osc', r], seed=hs))
    for f in ('osc', 'ship'):
        rec(f'rep{r} {f}|{f}(rep{r2})', heal(side(P[f, r], P[f, r2])))
        rec(f'rep{r} {f}|random', heal(side(P[f, r], rnd)))
    rec(f'rep{r} random|random', heal(side(rnd, S.params(S.Layers(16, seed=200 + r)))))
    all3 = S.overlay(side(P['still', r], P['osc', r]), P['ship', r], 32)
    rec(f'rep{r} all3 side steps1000', heal(all3, steps=1000))
    rec(f'rep{r} ship alone steps1000', heal(P['ship', r], steps=1000))
print('done')
