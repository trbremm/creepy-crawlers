"""REVIEW 2026-12-01 23:20, test 1: re-score existing rules zero-shot with the belly drag fixed (old) and scaled with the
number of legs (BELLY * n / 6).  python crawl_bellyscale.py  -> results/bellyscale_rescore.json and a markdown table.
20 fresh seeds per cell (200000..200019), 300 steps (6 s)."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_es
RULES = ['crawl_leg3_6_2_mb', 'crawl_leg3_6_4_mix', 'crawl_leg_6_1', 'crawl_leg_6_2', 'crawl_leg_6_3']
out = {}
print('| rule | legs | m, fixed drag | belly share | m, scaled drag | belly share |\n|---|---|---|---|---|---|')
for name in RULES:
    z = np.load(f'{HERE}/runs/{name}.npz', allow_pickle=True); kind = str(z['kind'])
    for L in (4, 6, 8, 12, 16, 24):
        row = {}
        for bs in (0, 1):
            crawl.BSCALE = bs; c = crawl_es.make(kind, L); r = [crawl_es.rollout(c, z['theta'], s, L, 300) for s in range(200_000, 200_020)]
            row[bs] = dict(x=float(np.mean([q['x'] for q in r])), belly=float(np.mean([q['belly'] for q in r])), n=20)
        out[f'{name}|{L}'] = dict(fixed=row[0], scaled=row[1])
        print(f"| {name} | {L} | {row[0]['x']:.1f} | {row[0]['belly']:.0%} | {row[1]['x']:.1f} | {row[1]['belly']:.0%} |", flush=True)
json.dump(out, open(f'{HERE}/results/bellyscale_rescore.json', 'w'), indent=1)
