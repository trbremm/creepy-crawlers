"""Data for the tissue experiment. Raw downloads live outside the repo (env VOLNET_DATA, default C:/Users/trbre/data/volnet):
  pannuke/data/fold{1,2,3}-*.parquet   PanNuke (RationAI/PanNuke on Hugging Face), 256x256 tiles at 0.25 um/px, CC BY-NC-SA 4.0
  kather/data/CRC_VAL_HE_7K-*.parquet  Kather CRC-VAL-HE-7K (1aurent/NCT-CRC-HE), 224x224 at 0.5 um/px, CC BY 4.0
  kather/pool500.npz                   500 patches per class sampled from NCT-CRC-HE-100K (see kather_pool.py)
Decoded arrays are cached under <VOLNET_DATA>/cache.

PanNuke is downsampled by 2 (to 0.5 um/px, 128x128) so nuclei have the same size as in the Kather patches.
load(split) -> X uint8 (N,128,128,3), D float32 (N,6,128,128). Each nucleus is a Gaussian (sigma SIGMA px) centred on its
centroid and normalised to sum to 1 inside the tile, so D[n, c].sum() is exactly the number of nuclei of type c.
Splits: train/val = folds 1+2 (a seeded 90/10 split of tiles), test = fold 3."""
import os, io, glob
import numpy as np
ROOT = os.environ.get('VOLNET_DATA', 'C:/Users/trbre/data/volnet')
CACHE = os.path.join(ROOT, 'cache')
TYPES = ['neoplastic', 'inflammatory', 'connective', 'dead', 'epithelial', 'total']
TISSUES = ['Adrenal Gland', 'Bile Duct', 'Bladder', 'Breast', 'Cervix', 'Colon', 'Esophagus', 'Head & Neck', 'Kidney', 'Liver',
           'Lung', 'Ovarian', 'Pancreatic', 'Prostate', 'Skin', 'Stomach', 'Testis', 'Thyroid', 'Uterus']
KATHER = ['ADI', 'BACK', 'DEB', 'LYM', 'MUC', 'MUS', 'NORM', 'STR', 'TUM']
SIGMA, S = 2.0, 128
_YY, _XX = np.mgrid[0:S, 0:S].astype(np.float32)


def _img(b):
    from PIL import Image
    return np.array(Image.open(io.BytesIO(b)).convert('RGB'))


def _decode_fold(k):
    """-> X uint8 (N,128,128,3), tissue (N,), nuclei: list of float arrays (n_i, 3) = (row, col, type) at 128x128 scale."""
    import pyarrow.parquet as pq
    from PIL import Image
    X, T, C = [], [], []
    for f in sorted(glob.glob(os.path.join(ROOT, 'pannuke', 'data', f'fold{k}-*.parquet'))):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            for r in pf.read_row_group(g).to_pylist():
                a = _img(r['image']['bytes']).astype(np.float32)
                X.append(a.reshape(S, 2, S, 2, 3).mean((1, 3)).round().astype(np.uint8))   # 2x2 area average
                T.append(r['tissue']); cs = []
                for m, c in zip(r['instances'], r['categories']):
                    rr, cc = np.nonzero(np.array(Image.open(io.BytesIO(m['bytes']))))
                    if len(rr): cs.append(((rr.mean() + 0.5) / 2 - 0.5, (cc.mean() + 0.5) / 2 - 0.5, c))   # pixel-centre convention
                C.append(np.array(cs, np.float32).reshape(-1, 3))
    return np.stack(X), np.array(T, np.int16), C


def density(nuc):
    """nuc (n,3) rows (row, col, type) -> (6,S,S) float32; each nucleus sums to 1 inside the tile."""
    D = np.zeros((6, S, S), np.float32)
    for r, c, t in nuc:
        g = np.exp(-((_YY - r) ** 2 + (_XX - c) ** 2) / (2 * SIGMA ** 2)); g /= g.sum()
        D[int(t)] += g
    D[5] = D[:5].sum(0)
    return D


def fold(k):
    """Cached decode of one PanNuke fold: X, tissue, nuclei (object array of (n,3) arrays)."""
    p = os.path.join(CACHE, f'pannuke_fold{k}.npz')
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True); X, T, C = _decode_fold(k)
        n = np.array([len(c) for c in C]); np.savez_compressed(p, X=X, tissue=T, n=n, nuc=np.concatenate(C) if len(C) else np.zeros((0, 3), np.float32))
    z = np.load(p); cut = np.cumsum(z['n'])[:-1]
    return z['X'], z['tissue'], np.split(z['nuc'], cut)


def _trainval():
    parts = [fold(1), fold(2)]
    X = np.concatenate([p[0] for p in parts]); T = np.concatenate([p[1] for p in parts]); C = parts[0][2] + parts[1][2]
    perm = np.random.default_rng(12345).permutation(len(X)); nval = len(X) // 10
    return X, T, C, perm[nval:], perm[:nval]


def load(split, with_tissue=False):
    if split == 'test': X, T, C = fold(3); idx = np.arange(len(X))
    else:
        X, T, C, tr, va = _trainval(); idx = tr if split == 'train' else va
    D = np.stack([density(C[i]) for i in idx])
    return (X[idx], D, T[idx]) if with_tissue else (X[idx], D)


def kather(which):
    """which: 'val' (CRC-VAL-HE-7K, the test set, all 7,180 patches) or 'pool' (500 per class from 100K). -> X uint8 (N,224,224,3), y."""
    if which == 'pool':
        z = np.load(os.path.join(ROOT, 'kather', 'pool500.npz')); return z['X'], z['y']
    p = os.path.join(CACHE, 'kather_val7k.npz')
    if not os.path.exists(p):
        import pyarrow.parquet as pq
        X, y = [], []
        for f in sorted(glob.glob(os.path.join(ROOT, 'kather', 'data', 'CRC_VAL_HE_7K-*.parquet'))):
            pf = pq.ParquetFile(f)
            for g in range(pf.metadata.num_row_groups):
                for r in pf.read_row_group(g).to_pylist(): X.append(_img(r['image']['bytes'])); y.append(r['label'])
        os.makedirs(CACHE, exist_ok=True); np.savez(p, X=np.stack(X), y=np.array(y, np.int16))
    z = np.load(p); return z['X'], z['y']


if __name__ == '__main__':
    for k in (1, 2, 3):
        X, T, C = fold(k); n = np.array([len(c) for c in C]); t = np.concatenate(C)[:, 2].astype(int)
        print(f'fold {k}: {len(X)} tiles, {n.sum()} nuclei, per tile mean {n.mean():.1f} median {np.median(n):.0f} max {n.max()}, empty tiles {(n == 0).sum()};',
              'per type', np.bincount(t, minlength=5).tolist(), '| colon tiles', int((T == 5).sum()), flush=True)
    X, D = load('val'); print('val', X.shape, D.shape, 'count check', float(np.abs(D[:, 5].sum((1, 2)) - D[:, :5].sum((1, 2, 3))).max()))
    Xk, yk = kather('val'); print('kather val', Xk.shape, np.bincount(yk).tolist())
