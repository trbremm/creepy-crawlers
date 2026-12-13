"""How many knock-gap 'letters' can a BOLT ear tell apart? (owner 12-12 22:33: a tap language for humans and both spheros)

Two knocks at a true gap g (0.15 to 1.50 s), plus human timing jitter (normal, sd 50 ms, on the second knock), on the twin's
clean (d = 0), in-between (0.25) and toddler (1) sensors. A frozen ear hears pulse times; we record whether it heard exactly
two knocks and the gap it measured. The alphabet is built greedily from the shortest reliable gap: the next letter is the
shortest gap whose measured-gap distribution overlaps the previous letter's in under 5 % of cases (both decoded by the
midpoint between their medians), and each letter must be heard as exactly two knocks in >= 90 % of recordings.

   python sphero/tapear_gaps.py OUT.json
"""
import json
import sys

import numpy as np
import torch

import tapear as T

GAPS = np.round(np.arange(.15, 1.501, .05), 2)
LEVELS = (0., .25, 1.)
N = 24
JITTER = .05


def recordings(level, seed):
    rng = np.random.default_rng(seed)
    out = []
    for g in GAPS:
        for _ in range(N):
            gg = max(.1, g + rng.normal(0, JITTER))
            out.append((float(g), T.record('quick', level, rng, gap=gg)))
    return out


def alphabet(stats):
    """stats: {gap: (fraction heard as two, list of measured gaps)} -> greedy list of letters"""
    letters = []
    for g in GAPS:
        two, meas = stats[float(g)]
        if two < .9 or len(meas) < 5:
            continue
        if not letters:
            letters.append(float(g)); continue
        prev = np.array(stats[letters[-1]][1]); cur = np.array(meas)
        cut = (np.median(prev) + np.median(cur)) / 2
        err = (np.mean(prev >= cut) + np.mean(cur < cut)) / 2
        if err < .05:
            letters.append(float(g))
    return letters


def main(out):
    torch.set_num_threads(4)
    ears = [(a, s) for a in ('hard', 'mix', 'easy') for s in (11, 29, 47)]
    res = {'gaps': GAPS.tolist(), 'levels': list(LEVELS), 'n': N, 'jitter_s': JITTER, 'ears': []}
    sets = {lv: recordings(lv, 4000 + int(100 * lv)) for lv in LEVELS}
    for arm, seed in ears:
        ck = torch.load(f'sphero/results/tapear/long/{arm}_s{seed}.pt'); ear = T.Ear(); ear.load_state_dict(ck['state']); ear.eval()
        entry = {'arm': arm, 'seed': seed, 'levels': {}}
        for lv in LEVELS:
            recs = [r for _, r in sets[lv]]
            ps = []
            for i in range(0, len(recs), 96):
                ps += T.ear_pulses(ear, recs[i:i + 96], 16, np.random.default_rng(716))
            stats = {}
            for g in GAPS:
                idx = [i for i, (gg, _) in enumerate(sets[lv]) if gg == float(g)]
                two = [len(ps[i]) == 2 for i in idx]
                meas = [ps[i][1] - ps[i][0] for i in idx if len(ps[i]) == 2]
                stats[float(g)] = (float(np.mean(two)), meas)
            letters = alphabet(stats)
            entry['levels'][str(lv)] = {'letters': letters, 'heard_two': {str(g): stats[float(g)][0] for g in GAPS},
                                        'median_gap': {str(g): float(np.median(stats[float(g)][1])) if stats[float(g)][1] else None for g in GAPS}}
            print(arm, seed, lv, len(letters), letters, flush=True)
        res['ears'].append(entry)
    json.dump(res, open(out, 'x'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
