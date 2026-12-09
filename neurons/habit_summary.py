"""Summary of the habituation runs (neurons/habit_school.py) -> neurons/results/habit_summary.json and table rows for docs/habit/."""
import json, os, glob
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'
ARMS = [('frozen startle part, no plasticity', [f'startle_s{s}' for s in (1, 2, 3)]),
        ('<b>startle part frozen + plastic input links</b> (5 schooled numbers)', [f'habit_links_on_startle_s{s}_s{s}' for s in (1, 2, 3)]),
        ('startle part frozen + adapting points (3 schooled numbers)', [f'habit_adapt_on_startle_s{s}_s{s}' for s in (1, 2, 3)]),
        ('… taught one kind only', ['habit_adapt_on_startle_s1_onekind_s1']),
        ('part + plastic links trained together', [f'habit_joint_links_s{s}' for s in (1, 2, 3)]),
        ('part + adapting points trained together', ['habit_joint_adapt_s1'])]
out = {}; rows = []
rng = lambda v: f'{min(v):.2f}' if abs(max(v) - min(v)) < 0.005 else f'{min(v):.2f}–{max(v):.2f}'
for label, names in ARMS:
    pr = [json.load(open(f'{R}/{n}.json'))['probe'] for n in names]; vals = [v for p in pr for v in p.values()]
    s = {k: [v[k] for v in vals] for k in ('tenth', 'kind', 'place', 'rested', 'r1')}; npass = sum(v['pass'] for v in vals)
    rules = [json.load(open(f'{R}/{n}.json')).get('rule') or json.load(open(f'{R}/{n}.json')).get('adapt') for n in names]
    out[label] = dict(runs=names, passed=f'{npass}/{len(vals)}', **{k: [round(min(v), 3), round(max(v), 3)] for k, v in s.items()}, rules=rules)
    rows.append(f'<tr><td>{label} ({len(names)})</td><td class="n">{rng(s["tenth"])}</td><td class="n">{rng(s["kind"])}</td><td class="n">{rng(s["place"])}</td><td class="n">{rng(s["rested"])}</td><td class="n">{npass}/{len(vals)}</td></tr>')
h = json.load(open(f'{R}/habit_adapt_hand.json'))
for k in ('startle_s1_eta0.05_g2.0', 'startle_s3_eta0.05_g2.0'):
    v = list(h[k].values()); out['hand adapt ' + k] = v
for r in rows: print(r)
json.dump(out, open(f'{R}/habit_summary.json', 'w'), indent=1)
