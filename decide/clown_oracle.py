"""Cheating hand for the clown world (decide/clown.py): grain = k x the TRUE distance to the goal. If even this cannot beat the best fixed
grain, the one-trick world does not pay for choosing the grain. Log 2026-12-09."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clown as C
seeds = list(range(9000, 9128))
class DO(C.Hand):
    def __init__(s, W, w, k): super().__init__(W, 'chunk', lmin=C.E('LMIN',4), lmax=C.E('LMAX',64)); s.w, s.kk = w, k
    def act(s, heard, th):
        ready = (s.phase == 1) & (s.k + 1 >= C.LISTEN)
        s.L = np.where(ready, np.clip(s.kk * s.w.dist() / (C.V * C.DT), s.lmin, s.lmax), s.L); return super().act(heard, th)
for k in (0.25, 0.5, 0.75, 1.0):
    w = C.Clown(seeds); b = DO(w.W, w, k); heard = np.zeros(w.W)
    for _ in range(int(C.SECS / C.DT)):
        m, th = b.act(heard, w.th); heard, p = w.step(m, th)
    s = w.score(); print(k, s['time'].mean().round(1), s['reached'].mean().round(2), s['pain'].mean().round(1))
