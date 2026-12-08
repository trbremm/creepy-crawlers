"""Topology test (2026-12-06): what value does the trained eigen dial take? Records the dial gain (1 + tanh(w . [transmitters,
segment length])) every tick for the 3 volumes after ES, 5 test objects (seed 31000) on 12, 16 and 24 segments.
  python tentdialprobe.py   -> results/feel/glue_dialprobe.json (mean, 5th and 95th percentile per seed and arm size)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch, numpy as np, tentglue as G, tentrfg as R
ps = R.sample_objects(10, 31000); out = {}
for s in (1, 2, 3):
    net = G.Vol(); net.load_state_dict(torch.load(f'{HERE}/runs/tglue_es_{s}.pt')); net.eval(); orig = net.forward; rec = []
    def fwd(x, st):
        rec.append(float((1 + torch.tanh(net.dial(torch.cat([st['tr'], x[:, 0, 24:25]], 1)))).mean())); return orig(x, st)
    net.forward = fwd; out[s] = {}
    for n in (12, 16, 24):
        rec.clear()
        for p in ps[:5]: G.rollout(p, n, net, False, False)
        out[s][n] = dict(mean=float(np.mean(rec)), p5=float(np.percentile(rec, 5)), p95=float(np.percentile(rec, 95)))
    print(s, json.dumps(out[s]), flush=True)
json.dump(out, open(f'{HERE}/results/feel/glue_dialprobe.json', 'w'), indent=1)
