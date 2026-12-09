import os, sys, json, numpy as np
os.environ.update(ARMS='1', CLOCK='delay', JOINTS='shared')
sys.path.insert(0, 'biped'); import run as RN
from multiprocessing import Pool
g0 = json.load(open('biped/results/gains_layers_s1_arms.json'))['gains']
def one(a):
    k, v, f, w = a
    g = dict(g0); g[k] = v
    r, _ = RN.episode('layers', 'exact', 1, 1.0, 700 + w, 9.0, (5.0, f, 0.1), g, speed=0.0)
    return a, not r['fell']
jobs = [(k, v, f, w) for k, vs in (('AP', (-6, -3, 0, 3, 6)), ('AV', (-2, -1, 1, 2)), ('ASW', (-1, 1))) for v in vs for f in (-150, -100, 100, 150) for w in range(3)]
with Pool(4) as p: res = p.map(one, jobs)
from collections import defaultdict
S = defaultdict(list)
for (k, v, f, w), up in res: S[(k, v, f)].append(up)
for key in sorted(S): print(key, np.mean(S[key]))
