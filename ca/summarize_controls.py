"""Pool results/controls_{grow,side}_rep<r>.json and the joint baselines -> results/controls_summary.md.
All numbers: % wrong on active cells, median [min-max] over replicates. Run from this folder: python summarize_controls.py"""
import json, glob, re, os
import numpy as np, torch
import spatial as S

med = lambda xs: f'{np.median(xs):.2f} [{min(xs):.2f}–{max(xs):.2f}]' if xs else '–'
L = ['# Controls for the composition claims', '',
     '% wrong on active cells, median [min–max] over replicates (n per table). Everything is trained on mixed scenes only.', '']

# joint baselines: one volume trained on mixed scenes from scratch
L += ['## Joint baselines (one volume trained on mixed scenes)', '', '| volume | n | mixed | still | osc | ship | soup |', '|---|---|---|---|---|---|---|']
for lab, pat, seeds in [('16 layers, 2,500 steps (the mixed parent)', 'runs/sp_mixed_{}.pt', [3, 13, 23]),
                        ('16 layers, 7,500 steps', 'runs/sp_mixed_D16_S7500_{}.pt', [7, 17, 27]),
                        ('48 layers, 2,500 steps', 'runs/sp_mixed_D48_S2500_{}.pt', [8, 18, 28])]:
    sc =[S.score(S.build(torch.load(pat.format(s))), 'act') for s in seeds if os.path.exists(pat.format(s))]
    L.append(f'| {lab} | {len(sc)} | ' + ' | '.join(med([s[f] for s in sc]) for f in ['mixed', 'still', 'osc', 'ship', 'soup']) + ' |')
L.append('')

for part, title in [('grow', 'Pruned slabs + 2 grown layers per seam, heal. Same-family rows: 1 parent set in 3 stacking orders, not 3 independent sets'),
                    ('fresh', 'No parents: fresh layers only, everything trained'), ('side', 'Full 16-layer slabs side by side. Same-family rows are n = 1: with the seams cut the output is the sum of the slabs, so stacking order does not matter and the 3 runs are identical')]:
    files = sorted(f for f in glob.glob(f'results/controls_{part}_rep*.json') if re.fullmatch(rf'results[\\/]controls_{part}_rep\d+\.json', f))
    if not files: continue
    R = [json.load(open(f)) for f in files]; CK = R[0]['checks']
    L += [f'## {title} (n = {len(R)} replicates)', '',
          '| partners | layers | trained | ' + ' | '.join(f'mixed @{k}' for k in CK) + f' | still @{CK[-1]} | osc | ship | soup |',
          '|---|---|---|' + '---|' * (len(CK) + 4)]
    for name in R[0]['cond']:
        rs = [r['cond'][name] for r in R if name in r['cond']]
        L.append(f"| {name} | {sorted({c['layers'] for c in rs})} | {sorted({c['trained_params'] for c in rs})} | "
                 + ' | '.join(med([c['checks'][str(k)]['mixed'] for c in rs]) for k in CK) + ' | '
                 + ' | '.join(med([c['checks'][str(CK[-1])][f] for c in rs]) for f in ['still', 'osc', 'ship', 'soup']) + ' |')
    if part == 'grow':
        L += ['', 'Layers kept by pruning: ' + '; '.join(f"{k} {v['n_kept']}" for k, v in sorted(R[0]['prune'].items()))]
    L.append('')
open('results/controls_summary.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L).encode('ascii', 'replace').decode())
