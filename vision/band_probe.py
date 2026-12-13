"""Moire as a fuzzy memory for speed constancy (person 12-12 22:52: "Maybe it should be more fuzzy, like an abstract imprecise memory just to
nudge the signal tuning" / "Moire?"). Does a coarse measure of the texture's spatial band, read from the still image the eye already has,
predict how loud the eye's motion report is for that texture? 64 drums (first textures), held turn +-0.2 for the true gain; band measures from
the brightness the eye sees at rest:
  beat k: energy of the image beaten against a built-in grating of k cycles per eye (|sum b_i e^(2 pi i k x/N)|^2), k = 1..4 (a moire with the
          eye's own lattice: what survives is the texture's power in that band);
  ratio:  neighbour difference energy / two-apart difference energy (a fine/coarse contrast).
  python -B vision/band_probe.py"""
import os, sys, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drum as DR
B, TT = 64, 55


def run(d):
    rng = np.random.default_rng(3); D = DR.Drum(B, 12, 2.0, 's1', rng); F = []; X = []
    orig = D.S.step
    def spy(x, st, _o=orig): X.append(x[..., 0].numpy().copy()); return _o(x, st)
    D.S.step = spy
    for t in range(TT): F.append(D.step(np.zeros(B, np.float32), d[:, t])[0])
    return np.stack(F, 1), np.stack(X, 1)


d = np.full((B, TT), 0.2, np.float32); d[B // 2:] = -0.2
F, _ = run(d); gain = (F[:, 15:] * np.sign(d[:, :1])).mean(1)
_, X = run(np.zeros((B, TT), np.float32)); img = X[:, 5:].mean(1); img = img - img.mean(1, keepdims=True); N = img.shape[1]
x = np.arange(N); feats = {}
for k in range(1, 5): feats[f'beat{k}'] = np.abs((img * np.exp(2j * np.pi * k * x / N)).sum(1)) ** 2
e1 = ((img - np.roll(img, 1, 1)) ** 2).mean(1); e2 = ((img - np.roll(img, 2, 1)) ** 2).mean(1); feats['ratio_fine_coarse'] = e1 / (e2 + 1e-6)
feats['contrast'] = img.std(1)
tot = sum(feats[f'beat{k}'] for k in range(1, 5)) + 1e-9
for k in range(1, 5): feats[f'share{k}'] = feats[f'beat{k}'] / tot
for k, v in feats.items(): print(f'{k:18s} corr with gain {np.corrcoef(v, gain)[0, 1]:+.2f}')
A = np.stack([np.ones(B)] + [feats[f'share{k}'] for k in range(1, 5)] + [feats['contrast']], 1)
half = B // 2; idx = np.random.default_rng(0).permutation(B); tr, te = idx[:half], idx[half:]
w = np.linalg.lstsq(A[tr], gain[tr], rcond=None)[0]; pred = A[te] @ w
print(f'linear map from band shares + contrast, fit on 32 drums, held-out 32: corr {np.corrcoef(pred, gain[te])[0, 1]:+.2f}; spread of gain/pred {np.std(gain[te] / pred) / np.mean(gain[te] / pred):.2f} vs raw {gain[te].std() / gain[te].mean():.2f}')
r = gain[te] - pred; print(f'held-out: gain sd {gain[te].std():.3f}, left after the map {r.std():.3f} (mean gain {gain[te].mean():.3f}): spread {gain[te].std() / gain[te].mean():.2f} -> {r.std() / gain[te].mean():.2f}')
