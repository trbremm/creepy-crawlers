"""Meadow evaluation of the boards on FRESH worlds (decide/choose.py; log 2026-12-09 decision volume).
  ARMS=blend,hand,sel:select_avg_s1,sel:select_avg_s1:shelf MS=1,2,3,0.5 WORLDS=256 python decide/evaluate.py
-> decide/results/eval<TAG>.json (one row per arm x density x part seed; means over worlds 9000.. 9000+WORLDS-1).
The senses (eye, hold) use seed k of the selector (sel:..._s<k>), else EYESEED (default 1). Same worlds for every arm."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import meadow as WD, choose as CH
ARMS = os.environ.get('ARMS', 'blend,hand').split(','); MS = [float(x) for x in os.environ.get('MS', '1').split(',')]
WORLDS, W0, TAG = int(os.environ.get('WORLDS', '256')), int(os.environ.get('W0', '9000')), os.environ.get('TAG', '')


def seed_of(arm):
    a = arm.split(':')
    return int(a[1].rsplit('_s', 1)[1]) if a[0] == 'sel' else int(os.environ.get('EYESEED', '1'))


def evaluate(arm, m, worlds, part=None, seed=None):
    k = seed if seed is not None else seed_of(arm); k = min(k, 3)                     # eye and hold seeds exist for 1-3
    res = {}
    for i in range(0, len(worlds), 64):
        s = WD.run(CH.Brain(arm, k, m, part=part), worlds[i:i + 64])
        for kk, v in s.items(): res.setdefault(kk, []).append(v)
    return {kk: np.concatenate(v) for kk, v in res.items()}


def main():
    rows = []; t0 = time.time(); worlds = list(range(W0, W0 + WORLDS))
    for arm in ARMS:
        for m in MS:
            if arm == 'blend' and m != 1 and False: continue
            r = evaluate(arm, m, worlds); row = dict(arm=arm, m=m, worlds=f'{W0}-{W0 + WORLDS - 1}', **{k: round(float(v.mean()), 3) for k, v in r.items()},
                                                    points_sem=round(float(r['points'].std() / np.sqrt(len(worlds))), 3))
            rows.append(row); print(json.dumps(row), f'{time.time() - t0:.0f}s', flush=True)
    fn = f'{HERE}/results/eval{TAG}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(rows, open(fn, 'w'), indent=1); print('wrote', fn)


if __name__ == '__main__':
    main()
