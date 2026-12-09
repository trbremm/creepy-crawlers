"""Heat sweep (log 2026-12-09 energy balance): is each trained part at its best "temperature"? Multiply every link of the fly's five arrow
adders by k (k > 1 hotter: larger spectral radius, slower settling; k < 1 colder) with nothing else changed, and measure fruit, crashes,
the adders' spectral radius and join error, on the analysis worlds. Not a fix (it changes the parts): a map of where the shelf sits.
  SEEDS=1,2,3 KS=0.6,0.8,0.9,1,1.1,1.2,1.4 MS=1 WORLDS=500,501,502,503 python energy/heat.py   -> energy/results/heat_fly<ETAG>.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rigs as R, energy as EN
from multiprocessing import Pool


def one(job):
    seed, m, w, k = job; t0 = time.time(); r = R.FlyRig(seed, m, w)
    for st in r.brain.A.inner.st: st.W = st.W * k
    V = [v for v in r.vols() if v.name in ('lean', 'level', 'steady', 'climb', 'turn')]; rec = EN.Recorder(V, keep=500); A, B, O = [], [], []
    while not r.done():
        r.step(); rec.tick({}); a, b, o = r.adder_io(); A.append(a); B.append(b); O.append(o)
    A, B, O = map(np.array, (A, B, O)); y = (A + B)[200:-1]; d = O[201:]
    err = float(np.sqrt(((d - y) ** 2).sum(-1).mean()) / np.sqrt((y ** 2).sum(-1).mean()))
    sp = EN.spectra(rec, 10); rho = float(np.mean([s['rho_median'] for s in sp.values()])); dc = float(np.mean([s['dc_gain'][0]['diag'] for s in sp.values()]))
    row = dict(seed=seed, m=m, world=w, k=k, eaten=r.eaten, crashes=r.crashes, rho=round(rho, 4), dc=round(dc, 4), join_err=round(err, 4), secs=round(time.time() - t0, 1))
    print(json.dumps(row), flush=True); return row


if __name__ == '__main__':
    S = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]; KS = [float(k) for k in os.environ.get('KS', '0.6,0.8,0.9,1,1.1,1.2,1.4').split(',')]
    MS = [float(m) for m in os.environ.get('MS', '1').split(',')]; W = [int(w) for w in os.environ.get('WORLDS', '500,501,502,503').split(',')]
    with Pool(int(os.environ.get('WORKERS', '4'))) as p: rows = p.map(one, [(s, m, w, k) for s in S for m in MS for k in KS for w in W], chunksize=1)
    fn = f'{HERE}/results/heat_fly{os.environ.get("ETAG", "")}.json'; json.dump(rows, open(fn, 'w'), indent=0); print('wrote', fn)
    from collections import defaultdict
    G = defaultdict(list)
    for r in rows: G[(r['m'], r['k'])].append(r)
    for key in sorted(G):
        rs = G[key]; print(key, 'fruit', round(np.mean([r['eaten'] for r in rs]), 2), 'crashes', sum(r['crashes'] for r in rs), 'rho', round(np.mean([r['rho'] for r in rs]), 3),
                          'dc', round(np.mean([r['dc'] for r in rs]), 3), 'join err', round(np.mean([r['join_err'] for r in rs]), 3), f'({len(rs)} runs)')
