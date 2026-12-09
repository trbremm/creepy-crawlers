"""Scaffold drives vs chain-integrator drives on the same 256 fresh worlds (log 2026-12-09 13:54).
  python decide/drive_summary.py -> decide/results/drive_summary.md (+ .json)"""
import os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, 'results')
rows = {}
for d in ('scaffold', 'chain'):
    for k in (1, 2, 3, 4):
        for r in json.load(open(f'{R}/eval_drv_{d}_s{k}.json')):
            arm = 'hand' if r['arm'] == 'hand' else 'gates'
            if arm == 'hand' and k == 4: continue                    # eye seed 3 again: the same board as k = 3
            rows.setdefault((arm, k, r['m']), {})[d] = r
lines = ['| board | seed | density | scaffold pts | chain pts | diff | caught s/c | starved s/c | exhausted s s/c |', '|---|---|---|---|---|---|---|---|---|']
out = []
for (arm, k, m), v in sorted(rows.items(), key=lambda x: (x[0][0], x[0][2] != 1, x[0][2], x[0][1])):
    s, c = v['scaffold'], v['chain']; dlt = c['points'] - s['points']
    out.append(dict(arm=arm, seed=k, m=m, scaffold=s['points'], chain=c['points'], diff=dlt, sem=max(s['points_sem'], c['points_sem'])))
    lines.append(f"| {arm} | {k} | {m:g}x | {s['points']:.2f} | {c['points']:.2f} | {dlt:+.2f} | {s['caught']:.2f}/{c['caught']:.2f} | {s['starved']:.2f}/{c['starved']:.2f} | {s['exhausted_s']:.1f}/{c['exhausted_s']:.1f} |")
for arm in ('hand', 'gates'):
    for band, ms in (('1x-3x', (1.0, 2.0, 3.0)), ('½x', (0.5,))):
        xs = [o['diff'] for o in out if o['arm'] == arm and o['m'] in ms]
        lines.append(f"\n{arm} {band}: mean diff {sum(xs) / len(xs):+.2f} pts over {len(xs)} boards; chain >= scaffold - 0.5 in {sum(x >= -0.5 for x in xs)}/{len(xs)}")
open(f'{R}/drive_summary.md', 'w').write('\n'.join(lines) + '\n'); json.dump(out, open(f'{R}/drive_summary.json', 'w'), indent=1); print('\n'.join(lines))
