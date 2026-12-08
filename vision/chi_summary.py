"""Summary table of chiasm.py results -> stdout and results/chi_summary.json"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); out = {}
for arm in ('one', 'mirpair', 'stack', 'chiasm', 'tied'):
    for s in (1, 2, 3):
        f = f'{HERE}/results/chi_{arm}_s{s}.json'
        if not os.path.exists(f): continue
        t = json.load(open(f))['test']; out[f'{arm}_s{s}'] = t
        row = lambda m, nb=1: ' '.join(f"{t[f'm{m}_N{n}_b{nb}']['err_med']:5.1f}" for n in (6, 8, 12, 16, 24, 32))
        bias = ' '.join(f"{t[f'm1_N{n}_b1']['bias']:+5.0f}" for n in (6, 8, 12, 16, 24, 32))
        w = ' '.join(f"{t[f'm1_N{n}_b1']['within15']:.2f}" for n in (6, 8, 12, 16, 24, 32))
        print(f'{arm:8s} s{s} | med err N6..32 m1: {row(1)} | m0.5: {row(0.5)} | m3: {row(3)} | within15 m1: {w} | bias m1: {bias} | 2 blobs m1: {row(1, 2)}')
json.dump(out, open(f'{HERE}/results/chi_summary.json', 'w'))
