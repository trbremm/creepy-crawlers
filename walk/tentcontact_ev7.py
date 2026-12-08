"""school 2 test: python ev7.py  (env STEP=7 SELFW=4) [run shown in the toy] [stats file] -> results/contact/eval_hard_s7.jsonl and, for the browser check, tentacle_toy/contact/ref_deliver_stats.json"""
import os, json, sys
import numpy as np, tentcontact as C
from multiprocessing import get_context
objs = C.sample_objects(100, 31_000)
def job(a):
    who, n, p = a
    th = C.load(who) if who == 'limp' else C.widen(np.load(f'{C.HERE}/runs/tcontact_hard_s7_{who}.npz')['theta'])
    r = C.episode(n, p, C.make(th, n)); return {k: r[k] for k in ('d0', 'd_end', 'd_best', 'released', 'principles', 'touch', 'selftouch', 'suck_touching', 'suck_free')}
rows = []; per = {}
with get_context('fork').Pool(2) as pool:
    for who, n in [('limp', 16), ('1', 16), ('2', 16), ('1', 24), ('2', 24)]:
        rs = pool.map(job, [(who, n, p) for p in objs]); f = lambda k: float(np.mean([r[k] for r in rs])); per[(who, n)] = rs
        row = dict(who=who, n=n, start_cm=100 * f('d0'), closest_cm=100 * f('d_best'), end_cm=100 * f('d_end'), let_go=f('released'), within15_and_let_go=float(np.mean([r['d_end'] < 0.15 and r['released'] > 0.9 for r in rs])),
                   within15=float(np.mean([r['d_end'] < 0.15 for r in rs])), within30=float(np.mean([r['d_end'] < 0.30 for r in rs])), score=f('principles'), touch=f('touch'), selftouch=f('selftouch'), suck_touching=f('suck_touching'), suck_free=f('suck_free'))
        rows.append(row); print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}), flush=True)
os.makedirs(f'{C.HERE}/results/contact', exist_ok=True); open(f'{C.HERE}/results/contact/eval_hard_s7.jsonl', 'w').write(''.join(json.dumps(r) + '\n' for r in rows))
show = sys.argv[1] if len(sys.argv) > 1 else '2'
json.dump(dict(objs=objs, d_end=[r['d_end'] for r in per[(show, 16)]], released=[r['released'] for r in per[(show, 16)]]), open(sys.argv[2] if len(sys.argv) > 2 else f'{C.HERE}/tentacle_toy/contact/ref_deliver_stats.json', 'w'))
