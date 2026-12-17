"""Summary of the fresh bend tests (library/results/bendsteer_*_fresh.json) -> results/bendsteer_summary.md and docs/bend/results.html"""
import os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = {'tank': 'legs steer, stiff body (as before)', 'hand': 'hand follow-the-leader rule', 'joint': 'bend board (relay pieces by distance)',
        'leaky': 'bend board, trained FOLLOW cells by distance'}
SHOW_LEAKY = os.environ.get('SHOW_LEAKY', 'follow_chain_avg_s3')       # the leaky rows on the page: the shelved FOLLOW cell (others are in the log)
rows = []
for f in sorted(glob.glob(f'{HERE}/results/bendsteer_*_fresh.json')):
    d = json.load(open(f)); T, A = d['turn'], d['arena']
    if d['arm'] == 'leaky':                                             # FOLLOW runs: arena with TURN=0; the turn test in a *_turn file (1x only)
        if SHOW_LEAKY not in f: continue
        tf = f.replace('_x2_', '_').replace('_x3_', '_').replace('_x0.5_', '_').replace('_fresh.json', '_turn.json')
        if d.get('dens', 1) == 1 and os.path.exists(tf): T = json.load(open(tf))['turn']
    q = lambda rev, sl, k: float(np.mean([r[k] for r in T if r['rev'] == rev and r['slalom'] == sl])) if T else float('nan')
    fa = lambda rev: [np.mean([r['eaten'] for r in A if r['rev'] == rev and r['bug'] == b]) for b in sorted({r['bug'] for r in A})]
    rows.append(dict(arm=d['arm'], legs=d['legs'], ns=d['ns'], dens=d.get('dens', 1), bugs=sorted({r['bug'] for r in A}), worlds=len(A) // max(1, 2 * len({r['bug'] for r in A})),
                     turn_r=float(np.mean([r['radius'] for r in T if not r['rev'] and not r['slalom']])) if T else float('nan'), turn_side=q(False, False, 'sideways'), turn_off=q(False, False, 'follow_err'),
                     sl_side=q(False, True, 'sideways'), sl_off=q(False, True, 'follow_err'), bsl_side=q(True, True, 'sideways'), bsl_off=q(True, True, 'follow_err'),
                     food=float(np.mean(fa(False))), food_b=fa(False), bfood=float(np.mean(fa(True))), bfood_b=fa(True),
                     a_side=float(np.mean([r['sideways'] for r in A if not r['rev']])), a_off=float(np.mean([r['follow_err'] for r in A if not r['rev']]))))
order = {'tank': 0, 'hand': 1, 'joint': 2, 'leaky': 3}
rows.sort(key=lambda r: (r['dens'] != 1, r['ns'], order[r['arm']], r['legs']))
lab = lambda r: NAME[r['arm']] + (' + legs steer' if r['arm'] != 'tank' and r['legs'] else '') + (f' at {r["dens"]:g}x density' if r['dens'] != 1 else '')
hdr = ['segments', 'turning', 'turn radius m', 'sideways (turn / slalom / back slalom)', 'trailing end off path m (turn / slalom / back slalom)', 'food per minute, head first (bugs A B C)', 'food per minute, tail first']
md = ['| ' + ' | '.join(hdr) + ' |', '|' + '---|' * len(hdr)]; html = ['<div class="scroll"><table><tr>' + ''.join(f'<th>{h}</th>' for h in hdr) + '</tr>']
for r in rows:
    c = [str(r['ns']), lab(r), f'{r["turn_r"]:.1f}', f'{r["turn_side"]:.3f} / {r["sl_side"]:.3f} / {r["bsl_side"]:.3f}', f'{r["turn_off"]:.2f} / {r["sl_off"]:.2f} / {r["bsl_off"]:.2f}',
         f'{r["food"]:.1f} ({" ".join(f"{x:.1f}" for x in r["food_b"])})', f'{r["bfood"]:.1f} ({" ".join(f"{x:.1f}" for x in r["bfood_b"])})']
    c = [x.replace('nan', '–') for x in c]                               # a row with no turn test
    md.append('| ' + ' | '.join(c) + ' |'); html.append('<tr>' + ''.join(f'<td{" class=n" if i > 1 else ""}>{x}</td>' for i, x in enumerate(c)) + '</tr>')
html.append('</table></div>')
note = ('Each row: bugs A, B, C (toy part mixes). Turn: steer 0.5 held 8 s after 4 s straight; slalom: steer +-0.5 switched every 3 s; '
        'one start per bug and sign (6 runs per cell). Sideways = share of segment-centre motion across the segment\'s own axis (0.5 s windows). '
        'Food: bug.py arena (20 m disc, 10 food, 60 s), 6 worlds per bug and direction; tail first the eyes sit at the tail. '
        'FOLLOW rows: the shelved cell follow_chain_avg_s3 (1 of 3 seeds holds at 16 segments; all 3 at 12; LOG 2026-12-09 09:08).')
open(f'{HERE}/results/bendsteer_summary.md', 'w').write('\n'.join(md) + '\n\n' + note + '\n')
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pandora.ship import write_pages
write_pages({"bend/results.html": '\n'.join(html) + f'\n<p class="note">{note}</p>\n'})
print('\n'.join(md)); print(note)
