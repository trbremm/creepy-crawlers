"""Pool results/mixgrow_rep<r>_tol<T>.json over replicates -> results/mixgrow_summary.md (median [min-max], active cells)."""
import json, glob, re
import numpy as np

L = ['# Mixing with pruning and growing: pooled over replicates', '',
     'All numbers: % wrong on active cells; median [min–max] over replicates (n shown per tolerance).', '']
med = lambda xs: f'{np.median(xs):.2f} [{min(xs):.2f}–{max(xs):.2f}]'
for tol in ['0.25', '1.0']:
    files = sorted(f for f in glob.glob(f'results/mixgrow_rep*_tol{tol}.json') if re.fullmatch(rf'results[\\/]mixgrow_rep\d+_tol{re.escape(tol)}\.json', f))
    if not files: continue
    R = [json.load(open(f)) for f in files]
    L += [f'## Pruning tolerance {tol} points (n = {len(R)} replicates)', '', '### Layers kept by pruning (per replicate)', '',
          '| parent | kept | band length | own-family test error before → after |', '|---|---|---|---|']
    for f in ['still', 'osc', 'ship', 'mixed', 'soup']:
        L.append(f"| {f} | {[r['prune'][f]['n_kept'] for r in R]} | {[r['prune'][f]['band_len'] for r in R]} | "
                 + ', '.join(f"{r['prune'][f]['test_before']['act'][f]:.2f} → {r['prune'][f]['test_after']['act'][f]:.2f}" for r in R) + ' |')
    L += ['', '### Conditions', '', '| condition | layers | trained weights | mixed | soup | still | osc | ship |', '|---|---|---|---|---|---|---|---|']
    for k in R[0]['mix']:
        if not all(k in r['mix'] for r in R): continue
        ms = [r['mix'][k]['score']['act'] for r in R]
        L.append(f"| {k} | {sorted({r['mix'][k]['layers'] for r in R})} | {sorted({r['mix'][k]['trained_params'] for r in R})} | "
                 + ' | '.join(med([m[f] for m in ms]) for f in ['mixed', 'soup', 'still', 'osc', 'ship']) + ' |')
    L.append('')
open('results/mixgrow_summary.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L).encode('ascii', 'replace').decode())
