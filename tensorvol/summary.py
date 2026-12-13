"""Tables for tensorvol results: median over seeds of RMSE / std(target) (product) and choice shares (choose).
  python tensorvol/summary.py   -> prints Markdown tables; writes tensorvol/results/summary.md"""
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'
out = []
rows = []
for name in ('product.json', 'product_slices.json'):
    if os.path.exists(f'{R}/{name}'): rows += json.load(open(f'{R}/{name}'))['rows']
cols = ['even_0.5', 'even_1', 'even_2', 'even_3', 'even_8', 'random_0.5', 'random_1', 'random_3']
for tg in ('ab', 'abc', 'aa'):
    out.append(f'\n**{tg}**: RMSE / std(target), median of 3 seeds [best, worst seed] (1.00 = no better than answering 0)\n')
    out.append('| arm | params | ' + ' | '.join(c.replace('_', ' ') + 'x' for c in cols) + ' |'); out.append('|' + '---|' * (len(cols) + 2))
    for arm in ('A', 'B', 'C', 'C2', 'C4', 'T', 'Td'):
        rs = [r for r in rows if r['target'] == tg and r['arm'] == arm]
        if not rs: continue
        cells = []
        for c in cols:
            v = [r[c] for r in rs if c in r]
            cells.append('' if not v else f'{np.median(v):.2f} [{min(v):.2f}, {max(v):.2f}]')
        out.append(f'| {arm} | {rs[0]["params"]} | ' + ' | '.join(cells) + ' |')
if os.path.exists(f'{R}/choose.json'):
    C = json.load(open(f'{R}/choose.json'))
    out.append(f'\n**choose**: share of {C["trials"]} trials that end with one option on and it is the taller (right / wrong / several)\n')
    ms = (0.5, 1, 2, 3)
    for K in (2, 3, 4):
        out.append(f'\nK = {K} options\n'); out.append('| arm | gap | ' + ' | '.join(f'{m:g}x' for m in ms) + ' |'); out.append('|---|---|' + '---|' * len(ms))
        for arm in ('T', 'G', 'L0.3', 'L1', 'L2'):
            for eps in (0.0, 0.02, 0.05, 0.2):
                rs = {r['m']: r for r in C['rows'] if r['arm'] == arm and r['K'] == K and r['eps'] == eps}
                if not rs: continue
                cell = lambda r: f"{r['right']:.2f} / {r['wrong']:.2f} / {r['several']:.2f}" + (f" / none {r['none']:.2f}" if r['none'] else '')
                out.append(f'| {arm} | {eps:g} | ' + ' | '.join(cell(rs[m]) if m in rs else ('(one size)' if arm == 'T' and m != 1 else '') for m in ms) + ' |')
txt = '\n'.join(out); print(txt); open(f'{R}/summary.md', 'w').write(txt + '\n')
