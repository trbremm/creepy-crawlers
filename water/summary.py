"""Collect the water results into water/results/summary.json (read by the page, docs/water/) and print them.
  python water/summary.py"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'; SHELF = os.path.join(HERE, '..', 'library', 'parts')
ld = lambda p: json.load(open(p)) if os.path.exists(p) else None
mean = lambda v: float(np.mean(v)); fm = lambda v: f'{np.mean(v):.1f}'
out = dict(fins=[])
tests = ld(f'{R}/fin_course_tests.json') or {}
for kind in ('sup', 'es'):
    for s in (1, 2, 3):
        m = ld(f'{SHELF}/fin_{kind}_s{s}.json')
        if not m: continue
        sc = m['scores']; course = tests.get(f'fin_{kind}_s{s}') or (sc.get('es') if kind == 'es' else None) or {}
        rmse = sc if kind == 'sup' else (ld(f'{SHELF}/fin_sup_s{s}.json') or {}).get('scores')
        out['fins'].append(dict(name=f'fin_{kind}_s{s}', seed=s, rmse=rmse if kind == 'sup' else None, course=course, ready=m.get('ready')))
if 'hand' in tests: out['fins'].insert(0, dict(name='hand glue', seed='–', rmse=None, course=tests['hand']))
rows = []
def day_rows(prefix, label):
    for f in sorted(g for g in glob.glob(f'{R}/{prefix}_day_*.json') if '3worlds' not in g):
        d = ld(f); mus = os.path.basename(f)[len(prefix) + 5:-5]
        for k, v in d.items():
            rows.append((label, k if k == 'hand_twin' else mus, k, mean(v['eaten']), len(v['eaten'])))
day_rows('fish', 'fish'); day_rows('octo', 'octopus')
for f, lab in ((f'{R}/crab_day.json', 'crab, claws'), (f'{R}/crab_day_eathead.json', 'crab, bug mouth (control)')):
    d = ld(f)
    if d:
        for k, v in d.items(): rows.append(('crab', lab, k, mean(v['eaten']), len(v['eaten'])))
html = ['<div class="scroll"><table><thead><tr><th>creature</th><th>muscle / rule</th><th>mix</th><th class="n">food per minute</th><th class="n">worlds</th></tr></thead><tbody>']
for c, mu, k, e, n in rows: html.append(f'<tr><td>{c}</td><td>{mu}</td><td>{k}</td><td class="n">{e:.1f}</td><td class="n">{n}</td></tr>')
html.append('</tbody></table></div>')
dens = []
for f in sorted(glob.glob(f'{R}/density_*.json')):
    cr = os.path.basename(f)[8:-5].split('_')[0]; d = ld(f); by = {}
    for r in d: by.setdefault((r['muscle'], r['m']), []).append(r['eaten'])
    for (mu, m), v in sorted(by.items()): dens.append((cr, mu, m, mean(v), len(v)))
if dens:
    ms = sorted({m for _, _, m, _, _ in dens}); keys = sorted({(c, mu) for c, mu, _, _, _ in dens})
    html.append('<h3>At other point densities (food per minute; wave chain, cord and fin cells at the density, links averaged)</h3><div class="scroll"><table><thead><tr><th>creature</th><th>muscle</th>'
                + ''.join(f'<th class="n">{m:g}×</th>' for m in ms) + '<th class="n">runs per cell</th></tr></thead><tbody>')
    for c, mu in keys:
        cells = {m: (e, n) for cc, mmu, m, e, n in dens if (cc, mmu) == (c, mu)}
        html.append(f'<tr><td>{c}</td><td>{mu}</td>' + ''.join(f'<td class="n">{cells[m][0]:.1f}</td>' if m in cells else '<td class="n">–</td>' for m in ms)
                    + f'<td class="n">{max(n for _, n in cells.values())}</td></tr>')
    html.append('</tbody></table></div>')
extra = ld(f'{R}/notes.json') or {}
out['html'] = extra.get('before', '') + '\n'.join(html) + extra.get('after', ''); out['fin_note'] = extra.get('fin_note', ''); out['best_fin'] = extra.get('best_fin')
json.dump(out, open(f'{R}/summary.json', 'w'), indent=1)
for r in rows: print(r)
for d in dens: print(d)
