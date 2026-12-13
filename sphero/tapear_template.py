"""A wired template ear for BOLT knocks: a remembered knock shape and a delay-line fit (owner 12-12 22:27: "signal
processing should impose a fitting from a memory pattern; simple creatures do that by wiring").

Nothing is trained by gradient. The template is the average shape of 20 knocks (own-noise magnitude against time since
the knock, 10 ms bins) recorded in the twin, as a real ball would record five to twenty knocks on arrival day. The ear fits
that template at every candidate knock time on a 10 ms grid, i.e. at sub-sample offsets of the readings: the fit is a
delay line whose taps carry the template (a matched filter). A knock is a local maximum of the fit above k times the fit's
spread over the quiet second. One threshold k per template variant is chosen on development worlds (seed 5000), never on
the exam worlds. The rhythm stage R is the same as for the learned ears.

   python sphero/tapear_template.py OUT.json
Variants: own (template from the same ladder level, like recording the real ball's own knocks), hard (template from d = 1
only, the toddler), clean (from d = 0 only). Three template seeds (independent template recordings) each.
"""
import json
import sys

import numpy as np

import tapear as T

BIN, SPAN, GRID_STEP, REFR = .01, .40, .01, .12
KS = (5, 8, 12, 20)
RHOS = (0., .3, .5)
TAIL = .30


def template(level, seed, n=20):
    rng = np.random.default_rng(seed)
    sums, counts = np.zeros(int(SPAN / BIN)), np.zeros(int(SPAN / BIN))
    for _ in range(n):
        r = T.record('single', level, rng)
        x, _, quiet = T.own_units(r); m = np.linalg.norm(x, axis=1); base = np.median(m[quiet])
        s = r['true_t'] - r['taps'][0]
        ok = (s >= 0) & (s < SPAN)
        np.add.at(sums, (s[ok] / BIN).astype(int), m[ok] - base); np.add.at(counts, (s[ok] / BIN).astype(int), 1)
    E = np.where(counts > 0, sums / np.maximum(counts, 1), 0)
    for i in range(len(E)):                    # fill empty bins from the left (slow sampling leaves gaps)
        if counts[i] == 0 and i: E[i] = E[i - 1]
    return np.clip(E, 0, None)


def magnitude(r):
    x, _, quiet = T.own_units(r); m = np.linalg.norm(x, axis=1)
    return r['t'] - r['t'][0], m - np.median(m[quiet])


def fit_curve(r, E, m=None):
    """fit of the template at candidate knock times tau (host clock), from the first second on"""
    t, m0 = magnitude(r)
    m = m0 if m is None else m
    taus = np.arange(0, t[-1] - .05, GRID_STEP)
    score = np.zeros(len(taus)); r2 = np.zeros(len(taus))
    for j, tau in enumerate(taus):
        s = t - tau; ok = (s >= 0) & (s < SPAN + TAIL)
        if ok.sum() < 1: continue
        idx = (s[ok] / BIN).astype(int)
        e = np.where(idx < len(E), E[np.minimum(idx, len(E) - 1)], 0.)    # the template, then a quiet tail
        ee = (e * e).sum()
        if ee <= 0: continue
        score[j] = (e * m[ok]).sum() / np.sqrt(ee)
        a = (e * m[ok]).sum() / ee                                         # fitted knock strength
        r2[j] = 1 - ((m[ok] - a * e) ** 2).sum() / max(1e-9, (m[ok] ** 2).sum())   # how much of the window the knock explains
    return taus, score, r2


def shape(t, tau, E):
    s = t - tau; idx = np.where(s >= 0, (s / BIN).astype(int), len(E))
    return np.where(idx < len(E), E[np.minimum(idx, len(E) - 1)], 0.)


def pulses(r, E, k, rho=0., trace=None, amin=None):
    """matching pursuit: fit the strongest knock, subtract its fitted template, fit again (up to 4 knocks).
    Overlapping knocks (a quick pair) are explained jointly instead of spoiling each other's fit."""
    t, m = magnitude(r) if trace is None else (r['t'] - r['t'][0], trace)
    taus, score, _ = fit_curve(r, E, m)
    q = taus < 1 - SPAN
    sd = max(1e-6, np.std(score[q])) if q.sum() > 3 else 1.
    thr = (np.median(score[q]) if q.sum() > 3 else 0) + k * sd
    res = m.copy(); found = []
    for _ in range(4):
        taus, score, r2 = fit_curve(r, E, res)
        ok = (taus >= 1) & np.array([all(abs(tau - f) >= REFR for f in found) for tau in taus])
        if not ok.any(): break
        j = int(np.argmax(np.where(ok, score, -np.inf)))
        e = shape(t, taus[j], E); a = (e * res).sum() / max(1e-9, (e * e).sum())
        if (a < amin if amin is not None else score[j] <= thr) or r2[j] < rho: break
        res = res - a * e; found.append(float(taus[j]))
    return sorted(f + r['t'][0] for f in found)


def main(out):
    levels = T.LEVELS
    exam = {lv: T.exam_set(lv) for lv in levels}
    dev = {lv: T.exam_set(lv, n_per=10, seed=5000) for lv in levels}
    res = {'levels': list(levels), 'ks': list(KS), 'models': []}
    for variant in ('own', 'hard', 'clean'):
        for seed in (11, 29, 47):
            temps = {lv: template({'own': lv, 'hard': 1., 'clean': 0.}[variant], 700 + seed + int(100 * lv)) for lv in levels}
            dev_score = {}
            for k in KS:
                for rho in RHOS:
                    acc = []
                    for lv in levels:
                        acc += [T.rhythm(pulses(r, temps[lv], k, rho)) == r['goal'] for r in dev[lv]]
                    dev_score[f'{k},{rho}'] = float(np.mean(acc))
            best = max(dev_score, key=dev_score.get); k, rho = float(best.split(',')[0]), float(best.split(',')[1])
            scores = {str(lv): T.summarize(exam[lv], [pulses(r, temps[lv], k, rho) for r in exam[lv]]) for lv in levels}
            res['models'].append({'arm': 'tmpl_' + variant, 'seed': seed, 'k': k, 'rho': rho, 'dev': dev_score, 'scores': {'16': scores},
                                  'templates': {str(lv): temps[lv].round(3).tolist() for lv in levels}})
            print(variant, seed, 'k', k, 'rho', rho, [scores[str(lv)]['acc'] for lv in levels], flush=True)
    json.dump(res, open(out, 'x'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
