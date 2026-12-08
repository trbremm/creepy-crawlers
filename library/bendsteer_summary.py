"""Summary of the fresh bend tests (library/results/bendsteer_*_fresh.json) -> results/bendsteer_summary.md and docs/bend/results.html"""
import os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = {'tank': 'legs steer, stiff body (as before)', 'hand': 'hand follow-the-leader rule', 'joint': 'bend board (relay pieces by distance)'}
rows = []
for f in sorted(glob.glob(f'{HERE}/results/bendsteer_*_fresh.json')):
    d = json.load(open(f)); T, A = d['turn'], d['arena']
    q = lambda rev, sl, k: float(np.mean([r[k] for r in T if r['rev'] == rev and r['slalom'] == sl]))
    fa = lambda rev: [np.mean([r['eaten'] for r in A if r['rev'] == rev and r['bug'] == b]) for b in sorted({r['bug'] for r in A})]
    rows.append(dict(arm=d['arm'], legs=d['legs'], ns=d['ns'], dens=d.get('dens', 1), bugs=sorted({r['bug'] for r in A}), worlds=len(A) // max(1, 2 * len({r['bug'] for r in A})),
                     turn_r=float(np.mean([r['radius'] for r in T if not r['rev'] and not r['slalom']])), turn_side=q(False, False, 'sideways'), turn_off=q(False, False, 'follow_err'),
                     sl_side=q(False, True, 'sideways'), sl_off=q(False, True, 'follow_err'), bsl_side=q(True, True, 'sideways'), bsl_off=q(True, True, 'follow_err'),
                     food=float(np.mean(fa(False))), food_b=fa(False), bfood=float(np.mean(fa(True))), bfood_b=fa(True),
                     a_side=float(np.mean([r['sideways'] for r in A if not r['rev']])), a_off=float(np.mean([r['follow_err'] for r in A if not r['rev']]))))
order = {'tank': 0, 'hand': 1, 'joint': 2}
rows.sort(key=lambda r: (r['dens'] != 1, r['ns'], order[r['arm']], r['legs']))
lab = lambda r: NAME[r['arm']] + (' + legs steer' if r['arm'] != 'tank' and r['legs'] else '') + (f' at {r["dens"]:g}x density' if r['dens'] != 1 else '')
hdr = ['segments', 'turning', 'turn radius m', 'sideways (turn / slalom / back slalom)', 'trailing end off path m (turn / slalom / back slalom)', 'food per minute, head first (bugs A B C)', 'food per minute, tail first']
md = ['| ' + ' | '.join(hdr) + ' |', '|' + '---|' * len(hdr)]; html = ['<div class="scroll"><table><tr>' + ''.join(f'<th>{h}</th>' for h in hdr) + '</tr>']
for r in rows:
    c = [str(r['ns']), lab(r), f'{r["turn_r"]:.1f}', f'{r["turn_side"]:.3f} / {r["sl_side"]:.3f} / {r["bsl_side"]:.3f}', f'{r["turn_off"]:.2f} / {r["sl_off"]:.2f} / {r["bsl_off"]:.2f}',
         f'{r["food"]:.1f} ({" ".join(f"{x:.1f}" for x in r["food_b"])})', f'{r["bfood"]:.1f} ({" ".join(f"{x:.1f}" for x in r["bfood_b"])})']
    md.append('| ' + ' | '.join(c) + ' |'); html.append('<tr>' + ''.join(f'<td{" class=n" if i > 1 else ""}>{x}</td>' for i, x in enumerate(c)) + '</tr>')
html.append('</table></div>')
note = ('Each row: bugs A, B, C (toy part mixes). Turn: steer 0.5 held 8 s after 4 s straight; slalom: steer +-0.5 switched every 3 s; '
        'one start per bug and sign (6 runs per cell). Sideways = share of segment-centre motion across the segment\'s own axis (0.5 s windows). '
        'Food: bug.py arena (20 m disc, 10 food, 60 s), 6 worlds per bug and direction; tail first the eyes sit at the tail.')
open(f'{HERE}/results/bendsteer_summary.md', 'w').write('\n'.join(md) + '\n\n' + note + '\n')
open(f'{HERE}/../docs/bend/results.html', 'w').write('\n'.join(html) + f'\n<p class="note">{note}</p>\n')
print('\n'.join(md)); print(note)
