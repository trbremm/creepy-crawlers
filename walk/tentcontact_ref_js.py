"""reference episodes for the browser parity check: python ref_js.py <cell tag> <seed> <out.json>   (env STEP, TUGX as for the lesson)"""
import os, sys, json
import numpy as np, tentcontact as C
tag, seed, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.environ['USE'] = tag; th = C.load(seed); objs = C.sample_objects(100, 31_000)[:4]; res = []
for p in objs:
    r, tr = C.episode(16, p, C.make(th, 16), trace=True)
    res.append(dict(p=p, tip=[[float(v) for v in t[0][-1]] for t in tr], obj=[[float(v) for v in t[1]] for t in tr], k=[int(t[3]) for t in tr], touch=r['touch'], segs=r['segs']))
json.dump(dict(step=C.STEP, tugx=C.TUGX if C.TUG else 0, halo=C.HALO if C.FIELD else 0, t_end=C.T_END, eps=res), open(out, 'w')); print(out, [round(e['touch'], 2) for e in res])
