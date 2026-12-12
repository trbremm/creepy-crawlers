"""Summary of the efference-copy runs (vision/efference.py, vision/optomotor.py) -> results/flyvision_summary.json and a printed table."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'; out = {}
for s in (1, 2, 3):
    f = json.load(open(f'{R}/eff_fwd_s{s}.json'))['test']; g = json.load(open(f'{R}/eff_inv_s{s}.json'))['test']; o = json.load(open(f'{R}/optomotor_f{s}_g{s}.json'))['results']
    out[s] = dict(forward=f, inverse=g, board=o)
    print(f'seed {s}')
    for k, r in f.items():
        print(f'  F {k}: eye corr FIR {r["fir_corr"]:.2f} | F at 0.5/1/2/3x', ' '.join(f'{r[f"F_m{m}_corr"]:.2f}' for m in ('0.5', '1', '2', '3')),
              f'| residual vs world raw {r["raw_vs_world"]:.2f} FIR {r["fir_vs_world"]:.2f} F', ' '.join(f'{r[f"F_m{m}_res_vs_world"]:.2f}' for m in ('0.5', '1', '2', '3')),
              f'| own-turn leak raw {r["raw_vs_self"]:.2f} F', ' '.join(f'{r[f"F_m{m}_res_vs_self"]:+.2f}' for m in ('0.5', '1', '2', '3')))
    for k, r in g.items():
        print(f'  G {k}: steps', ' '.join(f'{r[f"G_m{m}_steps_corr"]:.2f}' for m in ('0.5', '1', '2', '3')), '| mimic', ' '.join(f'{r[f"G_m{m}_mimic_corr"]:.2f}' for m in ('0.5', '1', '2', '3')),
              '| lag', r['G_m1_steps_lag'])
    for k, r in o.items():
        if 'cell2' in k: print(f'  board {k:32s} slip {r["slip"]:.3f} (drum {r["drum_speed"]:.3f})  voluntary gain {r["vol_gain"]:.2f}  spin {r["spin"]:.3f}')
json.dump(out, open(f'{R}/flyvision_summary.json', 'w'), indent=1)
