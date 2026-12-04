"""Entropy in Game of Life: how much information one step erases, and how coarse patch entropy falls as a soup turns to ash.
Usage: python entropy.py      -> results/entropy_life.json
1. Exhaustive small tori (4x4: 65,536 boards; 5x4: 1,048,576): with every board equally likely, the entropy of the next board
   H(f(X)) is below the input's n bits; the gap is the information one step erases. Repeated for k steps.
   Also: share of boards with no predecessor (Gardens of Eden), how many boards become empty, and preimage counts.
2. Soups on a 64x64 torus: coarse patch entropy (distribution of overlapping k x k patches, bits per cell) and density over
   500 steps, 32 soups at density 0.35."""
import json, numpy as np
from ca import ca_step


def patch_entropy(b, k=2):
    """b (n,H,W) binary. Entropy in bits per cell of the overlapping k x k patch distribution, per board."""
    code = np.zeros(b.shape, np.int64); bit = 0
    for i in range(k):
        for j in range(k): code |= np.roll(np.roll(b, -i, 1), -j, 2).astype(np.int64) << bit; bit += 1
    out = []
    for c in code.reshape(b.shape[0], -1):
        p = np.bincount(c, minlength=2 ** (k * k)) / c.size; p = p[p > 0]; out.append(float(-(p * np.log2(p)).sum() / (k * k)))
    return np.array(out)


def all_boards(h, w):
    n = h * w; idx = np.arange(2 ** n, dtype=np.int64)
    return ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8).reshape(-1, h, w)


def to_int(b):
    return (b.reshape(b.shape[0], -1).astype(np.int64) << np.arange(b.shape[1] * b.shape[2])).sum(1)


def exhaustive(h, w, steps=8):
    X = all_boards(h, w); n = h * w; res = dict(torus=f'{h}x{w}', boards=int(2 ** n), bits=n, per_step=[])
    cur = X
    for t in range(1, steps + 1):
        cur = np.concatenate([ca_step(cur[i:i + 65536], 'life') for i in range(0, len(cur), 65536)])
        codes = to_int(cur); cnt = np.bincount(codes, minlength=2 ** n); p = cnt[cnt > 0] / cnt.sum()
        H = float(-(p * np.log2(p)).sum())
        row = dict(step=t, H_bits=round(H, 3), erased_total=round(n - H, 3), reachable=int((cnt > 0).sum()),
                   empty_share=round(float(cnt[0] / cnt.sum()), 4))
        if t == 1:
            row['garden_of_eden_share'] = round(float((cnt == 0).mean()), 4)
            row['max_preimages'] = int(cnt.max()); row['median_preimages_of_reachable'] = float(np.median(cnt[cnt > 0]))
        res['per_step'].append(row); print(res['torus'], row, flush=True)
    return res


def soups(n=32, H=64, steps=500, p=0.35, seed=0):
    rng = np.random.default_rng(seed); b = (rng.random((n, H, H)) < p).astype(np.uint8); rows = []
    for t in range(steps + 1):
        if t in (0, 1, 2, 5, 10, 20, 50, 100, 200, 300, 500):
            e2, e3 = patch_entropy(b, 2), patch_entropy(b, 3)
            rows.append(dict(step=t, density=round(float(b.mean()), 4), h2=round(float(e2.mean()), 4), h3=round(float(e3.mean()), 4),
                             board_bits_h2=round(float(e2.mean() * H * H), 1)))
            print(rows[-1], flush=True)
        b = ca_step(b, 'life')
    return rows


if __name__ == '__main__':
    out = dict(exhaustive=[exhaustive(4, 4), exhaustive(5, 4)], soups=soups())
    json.dump(out, open('results/entropy_life.json', 'w'), indent=1)
