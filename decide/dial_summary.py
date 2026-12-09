"""Choice dial vs hand rule vs trained gate cells, chain drives, same 256 fresh worlds 9000-9255 (log 2026-12-09 15:36).
  python decide/dial_summary.py -> decide/results/dial_summary.md (+ .json)"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, 'results')
get = lambda f: {r['m']: r for r in json.load(open(f'{R}/{f}'))}
rows = []; lines = ['| seed | density | hand rule | trained gates | dial, by eye | dial, tuned (ES) | tuned caught / starved |', '|---|---|---|---|---|---|---|']
for k in (1, 2, 3):
    ch = json.load(open(f'{R}/eval_drv_chain_s{k}.json')); hand = {r['m']: r for r in ch if r['arm'] == 'hand'}; gates = {r['m']: r for r in ch if r['arm'] != 'hand'}
    v1, v2 = get(f'eval_dial_v1_s{k}.json'), get(f'eval_dial_v2_s{k}.json')
    for m in (1.0, 2.0, 3.0, 0.5):
        r = dict(seed=k, m=m, hand=hand[m]['points'], gates=gates[m]['points'], dial=v1[m]['points'], tuned=v2[m]['points'], sem=v2[m]['points_sem'])
        rows.append(r); lines.append(f"| {k} | {m:g}x | {r['hand']:.2f} | {r['gates']:.2f} | {r['dial']:.2f} | {r['tuned']:.2f} | {v2[m]['caught']:.2f} / {v2[m]['starved']:.2f} |")
for band, ms in (('1x-3x', (1.0, 2.0, 3.0)), ('½x', (0.5,))):
    sel = [r for r in rows if r['m'] in ms]; mean = lambda k: sum(r[k] for r in sel) / len(sel)
    lines.append(f"\n{band} ({len(sel)} boards): hand {mean('hand'):.2f}, gates {mean('gates'):.2f}, dial by eye {mean('dial'):.2f}, dial tuned {mean('tuned'):.2f} "
                 f"({100 * mean('tuned') / mean('hand'):.0f}% of hand); tuned >= hand - 0.5 in {sum(r['tuned'] >= r['hand'] - 0.5 for r in sel)}/{len(sel)}, tuned > gates in {sum(r['tuned'] > r['gates'] for r in sel)}/{len(sel)}")
open(f'{R}/dial_summary.md', 'w').write('\n'.join(lines) + '\n'); json.dump(rows, open(f'{R}/dial_summary.json', 'w'), indent=1); print('\n'.join(lines))
