"""Negated twin (follow-up to hybrid.py): a volume with bias, input gains and answer weights negated computes the same sums with every activity
negated (tanh is odd; links are linear in activity). Hybrid `half` loops of A with B's negated twin, 32 bits, for every ordered pair, against the
plain hybrid. Check: each twin alone equals its volume; A with A's own twin must fail (the code is flipped at both boundaries).
  python hybrid_neg.py -> results/hybrid_neg.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hybrid as H, modadd as MA
def twin(p): q = dict(p); q['bias'], q['gin'], q['ro'] = -p['bias'], -p['gin'], -p['ro']; return q
R = json.load(open(f'{HERE}/results/hybrid.json')); P = {k: H.load(H.VOLS[k][0]) for k in {r['A'] for r in R}}
n = 32; x, _ = MA.batch(np.random.default_rng(999 + n), 200, n); data = (x, x[..., 0].numpy(), x[..., 1].numpy())
for k in list(P)[:3]: print('twin alone', k, H.score((twin(P[k]), twin(P[k])), 'half', n, data)['exact'], flush=True)
out = []
for r in R:
    e = H.score((P[r['A']], twin(P[r['B']])), 'half', n, data)['exact']; out.append(dict(A=r['A'], B=r['B'], kind=r['kind'], plain=r['half_32']['exact'], neg=e))
    print(f"{r['A']:10s} + twin {r['B']:10s} {r['kind']:12s} plain {r['half_32']['exact']:.2f} twin {e:.2f}", flush=True)
json.dump(out, open(f'{HERE}/results/hybrid_neg.json', 'w'), indent=1)
for kind in ('self', 'same start', 'same weights', 'both differ'):
    S = [o for o in out if o['kind'] == kind]; b = np.array([max(o['plain'], o['neg']) for o in S]); t = np.array([o['neg'] for o in S])
    print(f"{kind:12s} {len(S)} pairs: twin >= .9 in {int((t >= .9).sum())}; better of the two >= .9 in {int((b >= .9).sum())}, >= .5 in {int((b >= .5).sum())}, median {np.median(b):.2f}", flush=True)
