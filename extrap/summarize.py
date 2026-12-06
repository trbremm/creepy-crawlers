"""Pool extrap/results/loopx_*.json into results/loopx_summary.md (tables per task: rows model x seed)."""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = {}
for f in sorted(glob.glob(f'{HERE}/results/loopx_*.json')):
    d = json.load(open(f))
    if d.get('steps') != 3000: continue
    R[(d['task'], d['model'], d['seed'])] = d
out = ['# Extrapolation as looping: results (`loopx.py`, 3,000 steps)', '']
pct = lambda x: f'{100 * x:.0f}'
for task in ['add', 'mvplace', 'mvrate']:
    out.append(f'## {task}'); out.append('')
    if task == 'add':
        sizes = ['n8', 'n16', 'n32', 'n64', 'n128', 'n256']
        out.append('Whole-number accuracy %, random / carry chain. Looped models at T = 4W; plain at its own depth L = 18; "cyc" = plain stack repeated to 4W.')
    else:
        sizes = ['v1', 'v2', 'v4', 'v6', 'v8', 'v12', 'v16', 'v24']
        out.append('Dot lands on the right cell, %. Looped models at T = 2W; plain at L = 24; "cyc" = plain stack repeated to 2W. Training |v| <= 4.')
    out.append('')
    out.append('| model | seed | ' + ' | '.join(sizes) + ' |'); out.append('|' + '---|' * (len(sizes) + 2))
    for model in ['plain', 'tied', 'coarse']:
        for s in [1, 2, 3]:
            d = R.get((task, model, s))
            if not d: continue
            t = d['test']
            keys = (['T=L', 'cyc T=4W'] if task == 'add' else ['T=L', 'cyc T=2W']) if model == 'plain' else (['T=4W'] if task == 'add' else ['T=2W'])
            for k in keys:
                row = []
                for n in sizes:
                    r = t[n][k]
                    row.append(f"{pct(r['random'])} / {pct(r['chain'])}" if task == 'add' else pct(r))
                out.append(f'| {model}{" " + k if model == "plain" else ""} | {s} | ' + ' | '.join(row) + ' |')
    out.append('')
    # settle sweep for looped models
    out.append('Looped models, settle sweep (k × W), ' + ('random / chain at 64 bits' if task == 'add' else 'at |v| = 12') + ':')
    out.append('')
    ks = ['T=1W', 'T=2W', 'T=4W', 'T=8W'] + (['T=16W'] if task == 'add' else [])
    out.append('| model | seed | ' + ' | '.join(ks) + ' |'); out.append('|' + '---|' * (len(ks) + 2))
    for model in ['tied', 'coarse']:
        for s in [1, 2, 3]:
            d = R.get((task, model, s))
            if not d: continue
            r = d['test']['n64' if task == 'add' else 'v12']
            out.append(f'| {model} | {s} | ' + ' | '.join((f"{pct(r[k]['random'])} / {pct(r[k]['chain'])}" if task == 'add' else pct(r[k])) for k in ks) + ' |')
    out.append('')
    out.append('Eigen dial (recurrent kernel × g at test), ' + ('random / chain at 8 and 64 bits, T = 4W' if task == 'add' else 'at |v| = 4 and 12, T = 2W') + ':')
    out.append('')
    gs = ['0.8', '0.9', '1.0', '1.1', '1.25']
    out.append('| model | seed | ' + ' | '.join(gs) + ' |'); out.append('|' + '---|' * (len(gs) + 2))
    for model in ['tied', 'coarse']:
        for s in [1, 2, 3]:
            d = R.get((task, model, s))
            if not d: continue
            cells = []
            for g in gs:
                if g == '1.0':
                    a = d['test']['n8' if task == 'add' else 'v4']['T=4W' if task == 'add' else 'T=2W']
                    b = d['test']['n64' if task == 'add' else 'v12']['T=4W' if task == 'add' else 'T=2W']
                else:
                    dd = d['test']['dial'][g]
                    a, b = (dd['n8'], dd['n64']) if task == 'add' else (dd['v4'], dd['v12'])
                f = (lambda r: f"{pct(r['random'])}/{pct(r['chain'])}") if task == 'add' else pct
                cells.append(f'{f(a)} · {f(b)}')
            out.append(f'| {model} | {s} | ' + ' | '.join(cells) + ' |')
    out.append('')
open(f'{HERE}/results/loopx_summary.md', 'w').write('\n'.join(out))
print('\n'.join(out))
