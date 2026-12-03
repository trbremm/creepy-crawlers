"""Final tests of the island run.  python arena_cross.py <tag> <gen> [worlds] [source island]
1. Cross test: each island's final population (30 spiders) in every scenario, WORLDS fresh worlds each (seeds 900000+),
   population alone (no other islands' spiders). Mean fitness, kills, food, deaths per world.
2. Bridge crossings: in the bridges scenario, how many spiders cross the chasm (centre goes from one side of x = 0 to the
   other while alive), for each island's population. -> results/arena/islands/cross_<tag>.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arena
tag, gen = sys.argv[1], int(sys.argv[2]); W = int(sys.argv[3]) if len(sys.argv) > 3 else 3
SC = ['open', 'forest', 'maze', 'bridges']; out = dict(cross={})
SRC = [sys.argv[4]] if len(sys.argv) > 4 else SC
for src in SRC:
    P = np.load(f'{HERE}/runs/arena/isl_{src}_p1_{tag}_g{gen}.npz')['pop']
    for dst in SC:
        rs = []
        for w in range(W):
            st = arena.generation(P, 900_000 + w, 90.0, 'legs', True, 2, scen=dst, record=(dst == 'bridges'), rec_every=5)
            r = dict(fit=float(st['fit'].mean()), top3=float(np.sort(st['fit'])[-3:].mean()), kills=int(st['kills'].sum()), food=int(st['eaten'].sum()),
                     alive=float(st['t_alive'].mean()), pit=int((st['cause'] == 'pit').sum()), starved=int((st['cause'] == 'starved').sum()))
            if dst == 'bridges':
                X = np.array([f['pos'][:, 0] for f in st['rec']]); A = np.array([f['alive'] for f in st['rec']])
                s0 = np.sign(X[0]); crossed = ((np.sign(X) != s0[None]) & A & (np.abs(X) > 3.5)).any(0); r['crossers'] = int(crossed.sum())
            rs.append(r)
        out['cross'][f'{src}->{dst}'] = {k: float(np.mean([q[k] for q in rs])) for k in rs[0]}
        print(f'{src:8s} -> {dst:8s} ' + '  '.join(f'{k} {v:7.1f}' for k, v in out['cross'][f'{src}->{dst}'].items()), flush=True)
json.dump(out, open(f'{HERE}/results/arena/islands/cross_{tag}_g{gen}' + (f'_{sys.argv[4]}' if len(sys.argv) > 4 else '') + '.json', 'w'), indent=1)
