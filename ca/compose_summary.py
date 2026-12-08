"""Tables from results/compose_runs.jsonl -> results/compose_summary.md (python compose_summary.py)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R = [json.loads(l) for l in open('results/compose_runs.jsonl')]
L = ['# Seamless composition (compose.py): summary', '', '% wrong cells on 256 test boards (% boards fully right in brackets). Lower is better.', '']
L += ['## Schools', '', '| school | curve | seed 1 | seed 2 | seed 3 |', '|---|---|---|---|---|']
f = lambda s: f"{s['err']:.2f} ({s['boards']:.0f})"
def w(sc):   # worse of the trained settle counts (the first two keys) | the untrained, longer one (rest check)
    ks = list(sc); out = f(max((sc[k] for k in ks[:2]), key=lambda x: x['err']))
    return out + (f" / {sc[ks[2]]['err']:.2f}" if len(ks) > 2 else '')
for k in ('life', 'count', 'fromcount'):
    for m in ('own', 'shared'):
        row = {d['seed']: d['score'] for d in R if d['cmd'] == 'school' and d['kind'] == k and d['mode'] == m}
        if row: L.append(f'| {k} | {m} | ' + ' | '.join(w(row[s]) if s in row else '' for s in (1, 2, 3)) + ' |')
L += ['', 'Each cell: worse of the two trained settle counts, % boards right in brackets, then after the slash % wrong at a longer settle count never trained (does it rest?).', '']
ARMS = ['handoff', 'merge', 'merge_oneway', 'membrane_start', 'membrane', 'glue']
for t in ('T1', 'T2'):
    L += [f'## {t}', '', '| curve | seed | ' + ' | '.join(ARMS) + ' |', '|' + '---|' * (len(ARMS) + 2)]
    for m in ('own', 'shared'):
        for d in sorted((d for d in R if d['cmd'] == 'compose' and d['task'] == t and d['mode'] == m), key=lambda d: d['seed']):
            L.append(f'| {m} | {d["seed"]} | ' + ' | '.join(w(d[a]) for a in ARMS) + ' |')
    for d in sorted((d for d in R if d['cmd'] == 'scratch' and d['task'] == t), key=lambda d: d['seed']):
        L.append(f'| scratch ({d["mode"]}, {d["steps"]} steps) | {d["seed"]} | ' + w(d['score']) + ' |' + ' |' * (len(ARMS) - 1))
    L += ['', 'Same format; hand-off has no rest column.', '']
open('results/compose_summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
