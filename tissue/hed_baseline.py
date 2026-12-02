"""Non-learned baseline for nucleus counting: blobs in the haematoxylin channel.
rgb2hed -> haematoxylin amount -> Gaussian smoothing (sigma S) -> local maxima above a threshold THR, at least MIN_DIST px apart.
S, THR and MIN_DIST are chosen on PanNuke train tiles (a 600-tile subset) by the relative count error, then scored once on val and test.
count(X, **params) is reused in stage 2 as the 'any nucleus detector' control.
Run: python hed_baseline.py  -> results/hed_baseline.json"""
import os, json, itertools
import numpy as np
from skimage.color import rgb2hed
from skimage.feature import peak_local_max
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__))


def hema(X, s):
    """X uint8 (N,H,W,3) -> smoothed haematoxylin amount (N,H,W)."""
    return np.stack([gaussian_filter(rgb2hed(x)[..., 0], s) for x in X])


def peaks(h, thr, min_dist):
    """h (H,W) -> (n,2) peak coordinates."""
    return peak_local_max(h, min_distance=min_dist, threshold_abs=thr, exclude_border=False)


def count(X, s=1.5, thr=0.05, min_dist=3):
    return np.array([len(peaks(h, thr, min_dist)) for h in hema(X, s)], float)


def rel(pred, true): return float(np.abs(pred - true).sum() / true.sum())


if __name__ == '__main__':
    import data
    Xtr, Dtr = data.load('train'); sub = np.random.default_rng(0).choice(len(Xtr), 600, replace=False)
    Xs, ts = Xtr[sub], Dtr[sub, 5].sum((1, 2)); grid = []
    for s in (1.0, 1.5, 2.0, 3.0):
        H = hema(Xs, s)
        for thr, md in itertools.product((0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10), (2, 3, 4, 5)):
            p = np.array([len(peaks(h, thr, md)) for h in H], float); grid.append((rel(p, ts), s, thr, md))
    grid.sort(); best = dict(s=grid[0][1], thr=grid[0][2], min_dist=grid[0][3])
    print('best on 600 train tiles:', best, 'rel', round(grid[0][0], 3), '| next:', [tuple(round(v, 3) for v in g) for g in grid[1:4]], flush=True)
    out = dict(params=best, train_subset_rel=grid[0][0], train_mean_total=float(Dtr[:, 5].sum((1, 2)).mean()))
    for split in ('val', 'test'):
        X, D, T = data.load(split, with_tissue=True); t = D[:, 5].sum((1, 2)); p = count(X, **best); col = T == 5
        out[split] = dict(n=len(X), mae=float(np.abs(p - t).mean()), rel=rel(p, t), r=float(np.corrcoef(p, t)[0, 1]), mean_true=float(t.mean()), mean_pred=float(p.mean()),
                          colon=dict(n=int(col.sum()), mae=float(np.abs(p - t)[col].mean()), rel=rel(p[col], t[col]), r=float(np.corrcoef(p[col], t[col])[0, 1])))
        print(split, json.dumps(out[split]), flush=True)
    path = f'{HERE}/results/hed_baseline.json'; assert not os.path.exists(path), 'never overwrite'
    json.dump(out, open(path, 'w'), indent=1)
