"""Table of library/results/lowdens/<job><TAG>.json: per condition, the mean of the key RMSE per seed (over clouds), seeds side by side."""
import json, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = dict(relay=['rmse_12', 'rmse_24'], wave=['rmse_alone_12', 'rmse_alone_24'], sum=['rmse_sum', 'rmse_diff'], seek=['rmse_late1'])
for job in sys.argv[1:] or ['relay', 'wave', 'sum', 'seek']:
    tag = os.environ.get('TAG', ''); d = json.load(open(f'{HERE}/results/lowdens/{job}{tag}.json')); rows = d['rows']
    parts = sorted({r['part'] for r in rows}); conds = list(dict.fromkeys(r['cond'] for r in rows)); kj = next(k for k in KEY if job.startswith(k))
    print(f'\n{job}{tag}: mean of {KEY[kj]} over clouds; columns = {parts}')
    for c in conds:
        v = [np.mean([np.mean([r[k] for k in KEY[kj]]) for r in rows if r['part'] == p and r['cond'] == c]) for p in parts]
        print(f'  {c:16s} ' + '  '.join(f'{x:.3f}' for x in v) + f'   mean {np.mean(v):.3f}')
