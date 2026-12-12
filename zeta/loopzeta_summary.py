"""Summary of zeta/loopzeta.py: rank agreement (Spearman) and AUC of each measure with head survival, on the energy-kit set (cloud seeds 0-5
at ½x, 0-1 at 1x-3x; measured before this hypothesis) and on a fresh set (seeds 6-11 at ½x, 2-3 at 1x-3x).
  python zeta/loopzeta_summary.py  -> zeta/results/loopzeta_summary.json and a table on stdout"""
import json, glob, os
import numpy as np
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__))
MEAS = ['rho_med', 'rho_max', 'cnt_min', 'tilt_max', 'tilt_mean', 'links', 'tr12_med', 'z1_med', 'z1_max', 'z1_per_pt',
        'nb_med', 'nb_max', 'wind_drop_med', 'wind_drop_min', 'wind_q_drop_med']


def auc(x, y):
    """P(x of a good ring > x of a bad ring), ties half; 0.5 = no information; values below .5 mean the measure points the other way"""
    x, y = np.asarray(x), np.asarray(y, bool); g, b = x[y], x[~y]
    if not len(g) or not len(b): return float('nan')
    return float(((g[:, None] > b[None]).sum() + 0.5 * (g[:, None] == b[None]).sum()) / (len(g) * len(b)))


rows = sum((json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, 'results', 'loopzeta_twoway_s*.json')))), [])
kit = [r for r in rows if (r['m'] < 1 and r['seed'] <= 5) or (r['m'] >= 1 and r['seed'] <= 1)]
fresh = [r for r in rows if r not in kit]
out = {}
for name, S in (('kit', kit), ('fresh', fresh), ('all', rows)):
    for sub, T in (('all_m', S), ('half', [r for r in S if r['m'] < 1])):
        a = np.array([r['alive'] for r in T]); good = a >= 0.9; res = {}
        for k in MEAS:
            x = np.array([r[k] for r in T], float)
            rho_s = spearmanr(x, a)[0] if np.ptp(x) > 0 else float('nan')
            res[k] = dict(spearman=None if np.isnan(rho_s) else round(float(rho_s), 3), auc_alive90=round(auc(x, good), 3))
        out[f'{name}/{sub}'] = dict(n=len(T), alive_mean=round(float(a.mean()), 3), measures=res)
json.dump(out, open(os.path.join(HERE, 'results', 'loopzeta_summary.json'), 'w'), indent=1)
keys = list(out)
print('measure'.ljust(16) + ''.join(k.ljust(22) for k in keys))
print(''.ljust(16) + ''.join(f"n={out[k]['n']} sp / auc".ljust(22) for k in keys))
for m in MEAS:
    print(m.ljust(16) + ''.join(f"{str(out[k]['measures'][m]['spearman']):>7} {out[k]['measures'][m]['auc_alive90']:>6}".ljust(22) for k in keys))
