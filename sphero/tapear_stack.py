"""Stack the two lessons (owner 12-12 22:28): the learned field ear gathers the evidence, a remembered knock does the fit.
The template is the mean of the frozen ear's own output (p of a knock, minus its quiet median) against time since the knock,
over 20 twin knocks at the same level; the fit is the matching pursuit of sphero/tapear_template.py on that output.
k and rho chosen on dev worlds (seed 5000), exam on seed 9000 like every other arm.

   python sphero/tapear_stack.py OUT.json
"""
import json
import sys

import numpy as np
import torch

import tapear as T
import tapear_template as M


def trace(ear, recs, rng_seed=716):
    X, D, _, _ = T.batch_tensors(recs)
    with torch.no_grad():
        P = torch.sigmoid(ear(X, D, T.sphere(16, np.random.default_rng(rng_seed)))).numpy()
    out = []
    for i, r in enumerate(recs):
        p = P[i, :len(r['t'])]; q = r['t'] - r['t'][0] < 1
        out.append(p - np.median(p[q]))
    return out


def template(ear, level, seed, n=20):
    rng = np.random.default_rng(seed)
    recs = [T.record('single', level, rng) for _ in range(n)]
    tr = trace(ear, recs)
    sums, counts = np.zeros(int(M.SPAN / M.BIN)), np.zeros(int(M.SPAN / M.BIN))
    for r, p in zip(recs, tr):
        s = r['true_t'] - r['taps'][0]; ok = (s >= 0) & (s < M.SPAN)
        np.add.at(sums, (s[ok] / M.BIN).astype(int), p[ok]); np.add.at(counts, (s[ok] / M.BIN).astype(int), 1)
    E = np.where(counts > 0, sums / np.maximum(counts, 1), 0)
    for i in range(1, len(E)):
        if counts[i] == 0: E[i] = E[i - 1]
    return np.clip(E, 0, None)


def main(out):
    torch.set_num_threads(2)
    levels = T.LEVELS
    exam = {lv: T.exam_set(lv) for lv in levels}
    dev = {lv: T.exam_set(lv, n_per=10, seed=5000) for lv in levels}
    KS, RHOS = (.2, .35, .5, .7), (0., .3, .5)    # KS here: least fitted knock strength, in units of the mean knock
    res = {'levels': list(levels), 'models': []}
    for arm in ('mix', 'hard'):
        for seed in (11, 29, 47):
            ck = torch.load(f'sphero/results/tapear/long/{arm}_s{seed}.pt'); ear = T.Ear(); ear.load_state_dict(ck['state']); ear.eval()
            temps = {lv: template(ear, lv, 700 + seed + int(100 * lv)) for lv in levels}
            dtr = {lv: trace(ear, dev[lv]) for lv in levels}; etr = {lv: trace(ear, exam[lv]) for lv in levels}
            dev_score = {}
            for k in KS:
                for rho in RHOS:
                    acc = [T.rhythm(M.pulses(r, temps[lv], k, rho, p, amin=k)) == r['goal'] for lv in levels for r, p in zip(dev[lv], dtr[lv])]
                    dev_score[f'{k},{rho}'] = float(np.mean(acc))
            best = max(dev_score, key=dev_score.get); k, rho = float(best.split(',')[0]), float(best.split(',')[1])
            scores = {str(lv): T.summarize(exam[lv], [M.pulses(r, temps[lv], k, rho, p, amin=k) for r, p in zip(exam[lv], etr[lv])]) for lv in levels}
            res['models'].append({'arm': 'stack_' + arm, 'seed': seed, 'k': k, 'rho': rho, 'dev': dev_score, 'scores': {'16': scores}})
            print(arm, seed, k, rho, [scores[str(lv)]['acc'] for lv in levels], flush=True)
    json.dump(res, open(out, 'x'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
