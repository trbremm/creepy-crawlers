import json, numpy as np, glob
def _rk(x):
    x = np.asarray(x, float); o = np.argsort(x); r = np.empty(len(x)); r[o] = np.arange(len(x)); return r
def spearmanr(a, b):
    return float(np.corrcoef(_rk(a), _rk(b))[0, 1]), float('nan')
P = json.load(open('results/settle_survey/predict_frozen_1110.json')); rows = []
for n, pr in P.items():
    r = json.load(open(f'results/settle_survey/{n}.json')); k, s = r['key'], r['sign']; e = r['exact1'][k]
    mean = {m: np.mean([x[k] for x in r[m]]) for m in ('none', 'rowsum', 'global', 'point', 'link')}
    # loss as fraction: for +1 metrics (fraction followed): (e - none)/e ; for rmse: (none - e)/none
    loss = (e - mean['none']) / e if s > 0 else (mean['none'] - e) / mean['none']
    gap = e - mean['none']; resc = {m: ((mean[m] - mean['none']) / gap if abs(gap) > 1e-9 else float('nan')) for m in mean}
    rank = 'holds' if loss < 0.10 else next((m for m in ('rowsum', 'global', 'point', 'link') if resc[m] >= 0.5), 'none works')
    rows.append((n, pr['L'], pr['BW'], loss, resc, rank))
    print(f"{n:22s} L {pr['L']:.2f} BW {pr['BW']:.3f} loss {loss:+.2f}  rescue rowsum {resc['rowsum']:+.2f} global {resc['global']:+.2f} point {resc['point']:+.2f} link {resc['link']:+.2f}  rank: {rank}")
L = [r[1] for r in rows]; BW = [r[2] for r in rows]; loss = [r[3] for r in rows]
print('Spearman loss~L %.2f p %.2f | loss~BW %.2f p %.2f' % (*spearmanr(loss, L), *spearmanr(loss, BW)))
lost = [r for r in rows if r[3] >= 0.10]
for m in ('point', 'link'):
    v = [r[4][m] for r in lost]
    print(f'among {len(lost)} losing parts: rescue {m} ~L %.2f ~BW %.2f' % (spearmanr(v, [r[1] for r in lost])[0], spearmanr(v, [r[2] for r in lost])[0]))
