"""Dump pulse times from the tap-ear exam worlds for another rhythm stage (e.g. node sphero/tapear-rhythm.cjs).
Sources: 'truth' (the true knock times: an ideal ear), and the frozen range- and toddler-schooled ears (5000 steps, 16 points).
   python sphero/tapear_pulses.py OUT.json"""
import json, sys
import numpy as np, torch
import tapear as T

def main(out):
    torch.set_num_threads(4)
    res = {'levels': [str(l) for l in T.LEVELS], 'sources': {}}
    sets = {str(lv): T.exam_set(lv) for lv in T.LEVELS}
    res['recs'] = {lv: [{'kind': r['kind'], 'goal': r['goal'], 't0': float(r['t'][0])} for r in s] for lv, s in sets.items()}
    res['sources']['truth'] = {lv: [[float(r['t'][0] - r['true_t'][0] + x) for x in r['taps']] for r in s] for lv, s in sets.items()}
    res['sources']['R_truth'] = None
    for arm in ('mix', 'hard'):
        for seed in (11, 29, 47):
            ck = torch.load(f'sphero/results/tapear/long/{arm}_s{seed}.pt'); ear = T.Ear(); ear.load_state_dict(ck['state']); ear.eval()
            res['sources'][f'{arm}_s{seed}'] = {lv: T.ear_pulses(ear, s, 16, np.random.default_rng(716)) for lv, s in sets.items()}
            print(arm, seed, flush=True)
    del res['sources']['R_truth']
    json.dump(res, open(out, 'x'))

if __name__ == '__main__':
    main(sys.argv[1])
