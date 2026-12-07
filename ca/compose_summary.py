"""Tables from results/compose_runs.jsonl -> results/compose_summary.md (python compose_summary.py)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R = [json.loads(l) for l in open('results/compose_runs.jsonl')]
L = ['# Seamless composition (compose.py): summary', '', '% wrong cells on 256 test boards (% boards fully right in brackets). Lower is better.', '']
L += ['## Schools', '', '| school | curve | seed 1 | seed 2 | seed 3 |', '|---|---|---|---|---|']
f = lambda s: f"{s['err']:.2f} ({s['boards']:.0f})"
for k in ('life', 'count', 'fromcount'):
    for m in ('own', 'shared'):
        row = {d['seed']: d['score'] for d in R if d['cmd'] == 'school' and d['kind'] == k and d['mode'] == m}
        if row: L.append(f'| {k} | {m} | ' + ' | '.join(f(max(row[s].values(), key=lambda x: x["err"])) if s in row else '' for s in (1, 2, 3)) + ' |')
L += ['', 'School scores are the worse of the two settle counts (5, 8).', '']
ARMS = ['handoff', 'merge', 'merge_oneway', 'membrane_start', 'membrane', 'glue']
for t in ('T1', 'T2'):
    L += [f'## {t}', '', '| curve | seed | ' + ' | '.join(ARMS) + ' |', '|' + '---|' * (len(ARMS) + 2)]
    for m in ('own', 'shared'):
        for d in sorted((d for d in R if d['cmd'] == 'compose' and d['task'] == t and d['mode'] == m), key=lambda d: d['seed']):
            L.append(f'| {m} | {d["seed"]} | ' + ' | '.join(f(max(d[a].values(), key=lambda x: x["err"])) for a in ARMS) + ' |')
    for d in sorted((d for d in R if d['cmd'] == 'scratch' and d['task'] == t), key=lambda d: d['seed']):
        L.append(f'| scratch ({d["mode"]}, {d["steps"]} steps) | {d["seed"]} | ' + f(max(d['score'].values(), key=lambda x: x['err'])) + ' |' + ' |' * (len(ARMS) - 1))
    L += ['', 'Each cell: the worse of the two settle counts scored (12 and 16 for merged pairs).', '']
open('results/compose_summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
