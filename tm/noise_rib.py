"""Noise on the joined ribbon machine (v3 parts): first wrong tick and where (cells relative to the exact head), 5 noise seeds per level.
  TS=1 HS=1 python noise_rib.py -> results/tmrib_noise_t<TS>_h<HS>_v3.json"""
import os, sys, json, torch
os.environ.setdefault('TAG', '_v3'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tmrib as R
TS, HS = int(os.environ.get('TS', 1)), int(os.environ.get('HS', 1)); tape, head = R.load('tape', TS), R.load('head', HS); out = []
for sig in (0.02, 0.05, 0.1):
    for rep in range(5):
        torch.manual_seed(3000 + rep); r = R.run_join(tape, head, 8, 1200, 0, sig); out.append(r)
        print(f't{TS} h{HS} sigma {sig} rep {rep}: first wrong tick {r["first_err"]}, where (cells from the head) {r["where_from_head"]}', flush=True)
json.dump(out, open(f'{os.path.dirname(os.path.abspath(__file__))}/results/tmrib_noise_t{TS}_h{HS}_v3.json', 'w'), indent=1)
