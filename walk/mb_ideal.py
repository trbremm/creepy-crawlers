"""Sanity anchor for mb4.py (general review, LOG 2026-12-05 23:2x): how well could ANY learner do on the live streams when lessons lie?
An ideal observer that knows the stream's statistics (flip rate, truth rate) and which odour is which keeps, per odour, the probability that it
is good: before each answer it allows for an unannounced flip, and after each taste it applies Bayes' rule with the truth rate.
Also: 'last taste' (believe the most recent taste) and 'vote' (majority of all tastes since the odour appeared; ignores flips).
Same streams and the same score as mb4's exams (seed 55, 500 x 600).   python mb_ideal.py -> results/mb_ideal.json"""
import json, numpy as np, torch
from mbschool import HERE
from mb_live import stream, score

def run(pt, pflip=0.02, B=500, P=8):
    D, Y, S, R, I, N = stream(B=B, seed=55, ptrue=pt, full=True); T = D.shape[1]; b = np.arange(B)
    p = np.full((B, P), 0.5); last = np.zeros((B, P)); votes = np.zeros((B, P)); out = {k: np.zeros((B, T)) for k in ('ideal', 'last_taste', 'vote')}
    for t in range(T):
        i = I[:, t]; n = N[:, t]; p[b[n], i[n]] = 0.5; last[b[n], i[n]] = 0; votes[b[n], i[n]] = 0
        q = p[b, i]; q = np.where(n, q, q * (1 - pflip) + (1 - q) * pflip)                      # a flip may have happened just now (not for a new odour)
        out['ideal'][:, t] = q - 0.5; out['last_taste'][:, t] = last[b, i]; out['vote'][:, t] = votes[b, i]
        d = D[:, t]; like_good = np.where(d > 0, pt, 1 - pt); like_bad = np.where(d > 0, 1 - pt, pt); post = q * like_good / (q * like_good + (1 - q) * like_bad + 1e-12)
        p[b, i] = np.where(d != 0, post, q); last[b, i] = np.where(d != 0, d, last[b, i]); votes[b, i] += d
    f = lambda a, dt=torch.float32: torch.tensor(a, dtype=dt)
    return {k: score(f(v), f(Y), f(S, torch.long), f(R, torch.long)) for k, v in out.items()}

if __name__ == '__main__':
    res = {}
    for name, pt in (('true90', 0.9), ('true75', 0.75), ('true60', 0.6), ('alltrue', 1.0)):
        res[name] = run(pt); print(name, '  '.join(f"{k}: right {v['right']:.1%} last200 {v['right_last_200']:.1%} rec {v['recovery_1']:.0%}" for k, v in res[name].items()), flush=True)
    json.dump(res, open(f'{HERE}/results/mb_ideal.json', 'w'), indent=1)
