"""Rung 5b: find a moving figure by its OPPOSITE direction to the world's flow (Director thread "Direct the vision ladder", 12-13 night).
Rung 5a (LOG 2026-12-13 02:21): a column's motion SIZE reads its texture's loudness, so figure-from-flow by magnitude fails. The SIGN survives.
JOB=probe: hand locators on the frozen shelf eye (figure_probe worlds), scored on all / opposing / same-direction worlds and camouflage.
  opp   argmax_i  -sgn(LP(mean m)) * LP_tau(m_i)            (most opposed column)
  oppn  same on m_i / (LP20(|m_i|) + 0.05)                  (each column in its own units)
  mag   argmax_i |m_i - mean m|  (rung 5a's magnitude locator, the control)
  hand  opp on a hand Reichardt detector per column (high-passed brightness, both neighbours): the scaffold baseline
Also `sign`: share of ticks the column under the figure (best of shifts -1..+2, the read-out sits ~1 column round from its slice) has the
figure's direction, on worlds where the figure moves against the background.
  python -B vision/oppose.py   -> results/oppose_probe.json;  MED=gmed_local_sign_s1 OSUF=_sign_s1 to swap the medulla, LAM=glam_bp_s1 the lamina"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import figure_probe as FP
TAU = float(os.environ.get('TAU', '4'))


def lp(a, tau):
    s = np.zeros_like(a); v = a[:, 0]
    for t in range(a.shape[1]): v = v + (a[:, t] - v) / tau; s[:, t] = v
    return s


def hand_emd(X):
    h = X - lp(X, 5); d = np.roll(h, 1, axis=1); d[:, 0] = 0
    return (d * np.roll(h, -1, 2) - h * np.roll(d, -1, 2)) + (np.roll(d, 1, 2) * h - np.roll(h, 1, 2) * d)


def locators(M, H):
    w = lp(M.mean(-1), 10)[..., None]; s = -np.sign(w); L = lp(np.abs(M), 20) + 0.05; sh = -np.sign(lp(H.mean(-1), 10))[..., None]
    return dict(hand=(sh * lp(H, TAU)).argmax(-1), opp=(s * lp(M, TAU)).argmax(-1), oppn=(s * lp(M / L, TAU)).argmax(-1), mag=np.abs(M - M.mean(-1, keepdims=True)).argmax(-1))


def scored(pick, P, sel):
    return round(FP.score(pick[sel], P[sel]), 3) if sel.any() else None


def sign_acc(S, P, vfig):
    col = np.round(P).astype(int); return max(float((np.sign(np.take_along_axis(S, ((col + k) % FP.N)[..., None], -1)[..., 0]) == np.sign(vfig)[:, None]).mean()) for k in (-1, 0, 1, 2))


def probe():
    res = {}; med = os.environ.get('MED'); orig = FP.E.load
    lam = os.environ.get('LAM')   # rung 5d: swap the lamina too (e.g. glam_bp_s1)
    if med or lam: FP.E.load = lambda name, seed, *a, **k: orig((med or name) if name == 'gmed_port_s1_c13' else ((lam or name) if name == 'glam_s2' else name), seed, *a, **k)
    for em in (1.0, 2.0, 3.0):
        for cond in ('oppose', 'moving', 'camo'):
            rng = np.random.default_rng(2077 + int(em)); M, X, P = FP.world(96, 140, rng, cond, em); H = hand_emd(X)[:, 20:]; M, P = M[:, 20:], P[:, 20:]
            vbg, vfig = FP.LAST['vbg'], FP.LAST['vfig']; opp = np.sign(vbg) != np.sign(vfig)
            r = {}
            for k, pick in locators(M, H).items():
                r[k] = dict(all=scored(pick, P, np.ones(len(P), bool)), opposing=scored(pick, P, opp), same=scored(pick, P, ~opp))
            r['n_opposing'] = int(opp.sum())
            if cond == 'oppose': r['sign'] = dict(eye=round(sign_acc(lp(M, 2), P, vfig), 3), hand=round(sign_acc(lp(H, 2), P, vfig), 3))
            res[f'm{em:g}_{cond}'] = r; print(em, cond, r, flush=True)
    json.dump(res, open(f'{HERE}/results/oppose_probe' + os.environ.get('OSUF', '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    {'probe': probe}[os.environ.get('JOB', 'probe')]()
