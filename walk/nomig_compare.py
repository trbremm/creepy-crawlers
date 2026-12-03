"""No-migration control vs island run: per world and 250-generation block, kills/gen, food/gen and the top-3 gate
weight on hunt and on food-seeking skills (food+forage+smell).  python nomig_compare.py -> results/arena/islands/nomig_compare.json"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
def load(n):
    d = {}
    for l in open(f'{HERE}/results/arena/{n}.jsonl'):
        r = json.loads(l)
        if 'migration' not in r: d[r['gen']] = r
    return d
runs = {}
for sc in ('open', 'forest', 'maze', 'bridges'):
    runs[(sc, 'islands')] = f'isl_{sc}_p1_1_x'
    runs[(sc, 'no migration')] = 'arena_legs_p1_1_nomig' if sc == 'open' else f'isl_{sc}_p1_1_nomig'
out = {}
for (sc, kind), n in runs.items():
    d = load(n)
    for b in range(0, 1000, 250):
        g = [x for x in range(b, b + 250) if x in d]
        if not g: continue
        m = lambda f: sum(f(d[x]) for x in g) / len(g)
        row = dict(n=len(g), kills=m(lambda r: r['kills']), food=m(lambda r: r['food']), hunt=m(lambda r: r['gate_top3'].get('hunt', 0)),
                   forage=m(lambda r: sum(r['gate_top3'].get(k, 0) for k in ('food', 'forage', 'smell'))))
        out[f'{sc}|{kind}|{b}'] = row
        print(f'{sc:8s} {kind:13s} {b:4d}-{b+249:<4d} n{len(g):4d} kills {row["kills"]:5.1f} food {row["food"]:5.0f} hunt {row["hunt"]:.2f} forage {row["forage"]:.2f}')
json.dump(out, open(f'{HERE}/results/arena/islands/nomig_compare.json', 'w'), indent=1)
