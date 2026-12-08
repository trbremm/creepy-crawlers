"""Mixed-seed chains from the shelf (LOG 2026-12-08 10:34, prediction L3): 20 random mixes of relay pieces (4 slices each, field slices at the
joins) at 16 and 96 segments, scored on the cord line as in school.py.  python library/mixcheck.py -> library/results/mix_relay.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib, school as S
pool = lib.shelf('chain', 'relay'); parts = {n: lib.load(n) for n in pool}; g = np.random.default_rng(7); res = []
for n in (16, 96):
    for i in range(20):
        while True:
            pick = [pool[j] for j in g.integers(0, len(pool), n // 4)]
            if len(set(pick)) > 1: break
        r = S.relay_score(None, [4] * (n // 4), np.random.default_rng(100 * n + i), B=32, parts=[parts[k] for k in pick]); res.append(dict(segments=n, mix=i, pick=pick, **r))
    e = [r for r in res if r['segments'] == n]
    print(f"relay mixes at {n}: every slice followed in {sum(r['followed'] == 1 for r in e)}/20; median share {np.median([r['followed'] for r in e]):.2f}; median tail RMSE {np.median([r['rmse_tail'] for r in e]):.3f}", flush=True)
json.dump(res, open(f'{HERE}/results/mix_relay.json', 'w'), indent=1)
