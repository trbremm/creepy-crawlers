"""Topology test (2026-12-06): which parts of the reach-feel-grab volume's fly-style wiring does the trained arm use?
Lesion at run time, no retraining: remove the hubs, the long links, the broadcast transmitters or the eigen dial (ABL env in
tentglue.py), one at a time and all together, from the volumes after ES (runs/tglue_es_{1,2,3}.pt), and measure held / caught /
touched / launched on the same 100 test objects (seed 31000) on 16 and 24 segments.
  python tentablate.py SEED   -> results/feel/glue_ablate_{SEED}.json
Note: removing the transmitters also removes them from the dial's input (the dial then sees only segment length).
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CONDS = ['', 'hub', 'll', 'tr', 'dial', 'hub,ll,tr,dial']
if __name__ == '__main__':
    seed = int(sys.argv[1]); out = {}
    for c in CONDS:   # one child per condition, because ABL is read once at import
        code = (f"import json, torch, tentglue as G; sd = torch.load('{HERE}/runs/tglue_es_{seed}.pt'); "
                f"print(json.dumps(G.evaluate(sd, sizes=(16, 24))))")
        r = subprocess.run([sys.executable, '-c', code], cwd=HERE, env={**os.environ, 'ABL': c}, capture_output=True, text=True)
        out[c or 'none'] = json.loads(r.stdout.strip().splitlines()[-1]); print(seed, c or 'none', json.dumps(out[c or 'none']), flush=True)
    json.dump(dict(net=f'tglue_es_{seed}.pt', count=100, objects_seed=31000, res=out), open(f'{HERE}/results/feel/glue_ablate_{seed}.json', 'w'), indent=1)
