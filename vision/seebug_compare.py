"""Compare seeing-bug arena files: mean food per condition and the paired difference (same bug, same world) against a reference.
  python seebug_compare.py   -> stdout and results/seebug_compare_A<OUT>.txt"""
import json, glob, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = {}
for f in sorted(glob.glob(f'{HERE}/results/seebug_arena_*.json')):
    for r in json.load(open(f)): R[(r['cond'], r['ns'], r['bug'], r['world'])] = r['eaten']
conds = sorted({k[0] for k in R}); lines = []
pairs = dict(seeA1='see1', seeA2='see2', seeA3='see3', seeA1_N8='see1_N8', seeA1_N24='see1_N24', seeA1_m2='seeA1')
for b in ('1', '2', '3'):
    for c in ('cal', 'norm'): pairs[f'seeA{b}_c{c}'] = f'see{b}'
for n in ('8', '24'):
    for c in ('cal', 'norm'): pairs[f'seeA1_N{n}_c{c}'] = f'see1_N{n}'
for ns in (4, 8):
    for c in conds:
        ks = [k for k in R if k[0] == c and k[1] == ns]
        if not ks: continue
        line = f'ns {ns} {c:10s} food {np.mean([R[k] for k in ks]):6.2f} ({len(ks)} runs)'
        for ref in ('old', pairs.get(c)):
            if not ref or ref == c: continue
            d = [R[k] - R[(ref,) + k[1:]] for k in ks if (ref,) + k[1:] in R]
            if d: line += f' | vs {ref}: {np.mean(d):+.2f} (better {sum(x > 0 for x in d)} / worse {sum(x < 0 for x in d)} of {len(d)})'
        lines.append(line)
print('\n'.join(lines)); open(f'{HERE}/results/seebug_compare_A' + os.environ.get('OUT', '') + '.txt', 'w').write('\n'.join(lines) + '\n')
