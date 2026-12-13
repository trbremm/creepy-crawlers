"""Toddler support adders: the input scale as a temperature knob (log 2026-12-13 02:30). Nothing trained; biped/growth_support.py untouched.

The toddler's support law (biped/growth_support.py Support) sends its two arrow sums (balance, levelling) through two frozen shelf field
adders, arrows x scale in and / scale out (scale 0.5 there). Balance is a small difference of two large opposing pulls, where the adders
fail (LOG 2026-12-12 22:04).
  JOB=record  python energy/toddler_scale.py  -> the (a, b) traffic of toddler episodes with exact sums (energy/results/toddler_traffic.npz)
  JOB=replay  python energy/toddler_scale.py  -> each adder seed x density x scale on that traffic: error vs the exact sum, overall and on
                                                 cancelling ticks (energy/results/toddler_replay<TAG>.json)
  JOB=live GAINS=1 ADDER=1 SCALES=0.5,0.2 python energy/toddler_scale.py -> recovered / 16 fresh starts per g x density x scale
Env: GAINS (toddler gains seed), ADDER (fsum seed), MS, SCALES, SEEDS0 (first fresh start), TESTS, TAG"""
import os, sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
for p in (ROOT / 'biped', ROOT / 'library'):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
os.environ.setdefault('SUMPART', 'fsum_L1H3_s{seed}')
import board, growth_support as GS

MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]
SCALES = [x if x == 'rule' else float(x) for x in os.environ.get('SCALES', '0.05,0.1,0.2,0.35,0.5,0.75').split(',')]
TRAIN_MEDIAN = 0.25   # median arrow length the shelf adder school fed (fly/sumcell.arrows_seq: lengths uniform 0-0.5)
TAG = os.environ.get('TAG', '')
REC_SEEDS = [900_000 + i for i in range(4)]


def gains(k): return GS.params_from(json.loads((ROOT / 'biped' / 'results' / f'growth_toddler_s{k}.json').read_text())['theta'])


class RecAdders(board.ExactAdders):
    """exact sums one tick late, recording what goes in (in the adder's own units: already x scale)"""
    def __init__(self, n, log): super().__init__(n); self.log = log
    def step(self, a, b): self.log.append((np.array(a, float), np.array(b, float))); return super().step(a, b)


def with_scale(S):
    """Support built with input scale S (its __init__ default is 0.5)"""
    init = GS.Support.__init__
    def new(self, body, p, loadgain=True, adders=None, scale=0.5, sense=None): init(self, body, p, loadgain, adders, S, sense)
    GS.Support.__init__ = new
    return init


def record():
    out = {}
    for k in (1, 2, 3):
        A, B, E = [], [], []
        for s in REC_SEEDS:
            for side in ('right', 'left'):
                log = []; GS.episode(0.0, gains(k), s, side, kick=3.0, adders=lambda: RecAdders(2, log))
                a = np.stack([x for x, _ in log]); b = np.stack([y for _, y in log]); A.append(a / 0.5); B.append(b / 0.5); E.append(len(a))
        out[f'a{k}'] = np.concatenate(A); out[f'b{k}'] = np.concatenate(B); out[f'ep{k}'] = np.array(E)
        print(k, 'ticks', out[f'a{k}'].shape, 'mean |a|', np.abs(out[f'a{k}']).mean(0).round(3), 'mean |a+b|', np.abs(out[f'a{k}'] + out[f'b{k}']).mean(0).round(3), flush=True)
    np.savez(HERE / 'results' / 'toddler_traffic.npz', **out)


def replay():
    T = np.load(HERE / 'results' / 'toddler_traffic.npz'); res = []
    for k in (1, 2, 3):                                     # traffic of gains k
        a, b, ep = T[f'a{k}'], T[f'b{k}'], T[f'ep{k}']; s = a + b
        cancel = (np.abs(a) > 0.1) & (np.abs(s) < 0.25 * (np.abs(a) + np.abs(b)))       # [t, law, comp]
        for adder in (1, 2, 3):
            for m in MS:
                for S in SCALES:
                    errs = []
                    i0 = 0
                    for e, n in enumerate(ep):
                        ad = board.make_adders('part', 2, seed=adder, m=m, rng=np.random.default_rng(1000 * adder + e)); o = np.zeros((n, 2, 2))
                        for t in range(n): o[t] = ad.step(a[i0 + t] * S, b[i0 + t] * S) / S
                        errs.append(o[1:] - s[i0:i0 + n - 1]); i0 += n
                    err = np.concatenate(errs); cm = cancel[1:] if False else np.concatenate([cancel[j0:j0 + n - 1] for j0, n in zip(np.cumsum([0] + list(ep[:-1])), ep)])
                    r = dict(traffic=k, adder=adder, m=m, scale=S, rmse=float(np.sqrt((err ** 2).mean())),
                             rmse_bal=float(np.sqrt((err[:, 0] ** 2).mean())), rmse_cancel=float(np.sqrt((err[cm] ** 2).mean())) if cm.any() else None,
                             bias_bal=err[:, 0].mean(0).round(4).tolist(), share_cancel=float(cm.mean()))
                    res.append(r); print(json.dumps(r), flush=True)
    json.dump(res, open(HERE / 'results' / f'toddler_replay{TAG}.json', 'w'), indent=1)


def rule_scale(k):
    """datasheet rule, no teacher and no outcome: per law, the scale that puts the median of the larger input arrow of the recorded
    exact-sum traffic (gains k, starts 900000-900003) at the median arrow length the adder was schooled on. -> [[S_balance], [S_level]]"""
    T = np.load(HERE / 'results' / 'toddler_traffic.npz'); a, b = T[f'a{k}'], T[f'b{k}']
    big = np.maximum(np.hypot(a[..., 0], a[..., 1]), np.hypot(b[..., 0], b[..., 1]))          # [t, law]
    return (TRAIN_MEDIAN / np.median(big, 0))[:, None]


def live():
    k, adder = int(os.environ.get('GAINS', '1')), int(os.environ.get('ADDER', os.environ.get('GAINS', '1')))
    s0, n = int(os.environ.get('SEEDS0', '900004')), int(os.environ.get('TESTS', '8')); p = gains(k); rows = []
    for S0 in SCALES:
        S = rule_scale(k) if S0 == 'rule' else S0; old = with_scale(S)
        try:
            for g in (0.0, 0.5, 1.0):
                for m in MS:
                    rec = 0
                    for s in range(s0, s0 + n):
                        for side in ('right', 'left'):
                            rng = np.random.default_rng(s * 7 + (side == 'left'))
                            r = GS.episode(g, p, s, side, kick=3.0, adders=lambda: board.make_adders('part', 2, seed=adder, m=m, rng=rng)); rec += r['recovered']
                    row = dict(gains=k, adder=adder, scale=S0 if S0 != 'rule' else ['rule'] + np.ravel(S).round(2).tolist(), g=g, m=m, recovered=rec, n=2 * n); rows.append(row); print(json.dumps(row), flush=True)
        finally: GS.Support.__init__ = old
    json.dump(rows, open(HERE / 'results' / f'toddler_live_g{k}_a{adder}{TAG}.json', 'w'), indent=1)


if __name__ == '__main__':
    dict(record=record, replay=replay, live=live)[os.environ.get('JOB', 'record')]()
