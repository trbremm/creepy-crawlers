"""Pool results/loopmem_<mode>_<seams>_s<seed>.json (main runs, no tag) into results/loopmem_summary.md.   python summarize_loopmem.py"""
import os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'
ARMS = [('hold', 'none'), ('hold', 'one'), ('hold', 'coarse'), ('hold', 'ruler'), ('hold', 'random'), ('travel', 'none'), ('travel', 'one'), ('travel', 'ruler')]
L = []; f2 = lambda x: f'{x:.2f}'
L.append('# Pattern memory on the looping point cloud, with seams (ribbon/loopmem.py)\n')
L.append('Kept (share of the pattern) at waits 0 / 20 / 80 / 320, then at 320: weight on the coarse / middle / fine wave (size wherever it sits in brackets), and kept at 320 with hearing off. Seeds 1 / 2 / 3 on separate lines.\n')
L.append('| arm | seed | kept G0 / 20 / 80 / 320 | G320 coarse / middle / fine (size) | drop 20 → 320: coarse / middle / fine | hearing off, G320 |')
L.append('|---|---|---|---|---|---|')
means = {}
for mode, seams in ARMS:
    for s in (1, 2, 3):
        p = f'{R}/loopmem_{mode}_{seams}_s{s}.json'
        if not os.path.exists(p): L.append(f'| {mode} {seams} | {s} | (missing) | | | |'); continue
        d = json.load(open(p)); t = d['test']['final']; g = lambda G, k: t[f'g{G}'][k]
        kept = ' / '.join(f2(g(G, 'kept')) for G in (0, 20, 80, 320))
        sc = ' / '.join(f2(g(320, k)) for k in ('coarse', 'middle', 'fine')) + ' (' + ' '.join(f2(g(320, 'amp_' + k)) for k in ('coarse', 'middle', 'fine')) + ')'
        dr = ' / '.join(f2(g(20, k) - g(320, k)) for k in ('coarse', 'middle', 'fine'))
        L.append(f"| {mode} {seams} | {s} | {kept} | {sc} | {dr} | {f2(d['test']['deaf']['g320']['kept'])} |")
        means.setdefault((mode, seams), []).append([g(20, 'kept'), g(320, 'kept'), g(20, 'coarse') - g(320, 'coarse'), g(20, 'fine') - g(320, 'fine')])
L.append('\n| arm | mean kept G20 | mean kept G320 | mean coarse drop | mean fine drop | runs |')
L.append('|---|---|---|---|---|---|')
for k, v in means.items():
    n = len(v); m = [sum(x[i] for x in v) / n for i in range(4)]
    L.append(f'| {k[0]} {k[1]} | {f2(m[0])} | {f2(m[1])} | {f2(m[2])} | {f2(m[3])} | {n} |')
open(f'{R}/loopmem_summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
