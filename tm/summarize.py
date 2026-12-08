"""Pool tm results into results/tm_summary.md: one-tick scores, long runs (eval), noise sweep, halt light."""
import json, glob, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'; L = []
L.append('# Imprecise Turing machine: summary\n\n## Training (one tick, 1,000 random 12-cell tapes, clean inputs)\n\n| arm | seed 1 | seed 2 | seed 3 |\n|---|---|---|---|')
for a in 'abc':
    L.append(f'| {a} | ' + ' | '.join(f"{json.load(open(f'{R}/tm_{a}_s{s}.json'))['one_tick_exact']:.3f}" if os.path.exists(f'{R}/tm_{a}_s{s}.json') else '-' for s in (1, 2, 3)) + ' |')
L.append('\n## Long runs, no added noise (first wrong tick; "ok" = none in the run)\n\n| arm s | ' + ' | '.join(f'n={n}' for n in (4, 6, 8, 12, 16, 32, 64)) + ' |\n|---|' + '---|' * 7)
for f in sorted(glob.glob(f'{R}/tm_eval_*.json')):
    ev = json.load(open(f)); nm = os.path.basename(f)[8:-5]
    for mode in ('soft', 'clean'):
        row = {r['n']: r for r in ev if r['mode'] == mode}
        L.append(f'| {nm} {mode} | ' + ' | '.join(('ok' if row[n]['first_err'] is None else str(row[n]['first_err'])) + (f" (halt {row[n]['halt_vol']}/{row[n]['halt_true']})" if row[n]['halt_true'] else '') if n in row else '-' for n in (4, 6, 8, 12, 16, 32, 64)) + ' |')
L.append('\n## Noise sweep (soft feedback; first wrong tick in 3 noise seeds, of 5,000; eps = tape blur per tick, sigma = neuron noise)\n')
sw = {os.path.basename(f)[9:-5]: json.load(open(f)) for f in sorted(glob.glob(f'{R}/tm_sweep_*.json'))}
if sw:
    conds = [(r['n'], r['eps'], r['sigma']) for r in next(iter(sw.values()))]
    L.append('| n, eps, sigma | ' + ' | '.join(sw) + ' |\n|---|' + '---|' * len(sw))
    for c in conds:
        cell = lambda v: '/'.join('ok' if x is None else str(x) for x in v)
        L.append(f'| {c[0]}, {c[1]}, {c[2]} | ' + ' | '.join(cell(next(r['first_err'] for r in v if (r['n'], r['eps'], r['sigma']) == c)) for v in sw.values()) + ' |')
L.append('\n## Halt light (OR tree, 3 tree seeds per machine): exact = lit first at the true halt tick, no false alarms, no misses\n\n| machine | sigma | exact cases | false alarms | misses |\n|---|---|---|---|---|')
H = {}
for f in sorted(glob.glob(f'{R}/halt_*.json')):
    b = os.path.basename(f)[5:-5]; sig = b.split('_sig')[1] if '_sig' in b else '0'; m = b.split('_t')[0]
    for r in json.load(open(f)):
        h = H.setdefault((m, sig), [0, 0, 0, 0]); h[0] += r['first_lit'] == r['halt_true'] and r['false_alarms'] == 0 and r['misses'] == 0; h[1] += 1; h[2] += r['false_alarms']; h[3] += r['misses']
for (m, sig), h in sorted(H.items()): L.append(f'| {m} | {sig} | {h[0]}/{h[1]} | {h[2]} | {h[3]} |')
open(f'{R}/tm_summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
