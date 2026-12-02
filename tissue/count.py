"""Stage 1 of tissue/PLAN.md: train a nucleus density counter (volume.Volume, or the PlainCNN control) and score it.
The model predicts 6 density maps (5 nucleus types + total); a count is the sum of a map.

Env: DEV (cpu/cuda; default cuda if available), SEED (0), D (16), T (12), STEPS (5000), BS (16), LR (3e-3),
     MODEL (volume | cnn; the cnn gets the same number of weights as the volume with this D), CNN_DEPTH (4),
     TAG (suffix for output names), EVAL_EVERY (500), JITTER (1 = HED colour jitter on), JIT_F (0.2), JIT_O (0.01),
     FAST (0; 1 = Volume as one banded convolution, same maths), SYNTH (0 = real data via data.py; 1 = synthetic blobs),
     SYNTH_N (1500 synthetic training tiles).
Outputs: runs/count_<MODEL>_D<D>_T<T>_<SEED><TAG>.pt, results/<same>.json and .png (a numeric suffix is added rather
than overwriting an earlier result)."""
import os, sys, json, time
import numpy as np, torch, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from volume import Volume, PlainCNN
torch.set_num_threads(1)

E = os.environ.get
DEV = E('DEV', 'cuda' if torch.cuda.is_available() else 'cpu')
SEED, D_, T_ = int(E('SEED', '0')), int(E('D', '16')), int(E('T', '12'))
STEPS, BS, LR = int(E('STEPS', '5000')), int(E('BS', '16')), float(E('LR', '3e-3'))
MODEL, CNN_DEPTH, TAG = E('MODEL', 'volume'), int(E('CNN_DEPTH', '4')), E('TAG', '')
EVAL_EVERY, JITTER, FAST = int(E('EVAL_EVERY', '500')), int(E('JITTER', '1')), int(E('FAST', '0'))
JIT_F, JIT_O = float(E('JIT_F', '0.2')), float(E('JIT_O', '0.01'))
SYNTH, SYNTH_N = int(E('SYNTH', '0')), int(E('SYNTH_N', '1500'))
SCALE = 100.0          # targets are multiplied by this for the loss; predictions are divided by it when counting
TYPES = ['neoplastic', 'inflammatory', 'connective', 'dead', 'epithelial', 'total']


# ---------------------------------------------------------------- synthetic data (stand-in until data.py exists)
_COL = np.array([[.35, .15, .50], [.15, .10, .35], [.55, .30, .60], [.20, .10, .10], [.40, .22, .68]])   # one colour per type
_DIA = [(10, 18), (6, 9), (6, 14), (6, 8), (10, 16)]                                                      # diameter range, px
_ELONG = [1.2, 1.1, 2.2, 1.1, 1.4]                                                                        # largest axis ratio


def synthetic(n, seed, size=128, sigma=2.0):
    """n tiles in the data.load format: X uint8 (n, size, size, 3); Dn float32 (n, 6, size, size).
    0-40 dark blobs per tile, of 5 types (colour, size and elongation differ), on a pinkish noisy background.
    Each blob adds a Gaussian (sigma px) that sums to 1 to its type's channel and to channel 5."""
    rng = np.random.default_rng(seed); X = np.zeros((n, size, size, 3), np.float32); Dn = np.zeros((n, 6, size, size), np.float32)
    for i in range(n):
        low = rng.normal(0, 0.05, (1, 3, 9, 9)).astype(np.float32)   # smooth background texture
        low = Fn.interpolate(torch.from_numpy(low), size=(size, size), mode='bicubic', align_corners=True)[0].permute(1, 2, 0).numpy()
        img = np.array([.93, .76, .86], np.float32) + rng.normal(0, 0.03, 3) + low + rng.normal(0, 0.03, (size, size, 3))
        k = int(rng.integers(0, 41)); mix = rng.dirichlet(np.full(5, 0.7))
        for _ in range(k):
            t = int(rng.choice(5, p=mix)); cy, cx = rng.uniform(0, size - 1, 2)
            d = rng.uniform(*_DIA[t]); ar = rng.uniform(1, _ELONG[t]); a, b = d / 2, max(d / 2 / ar, 3.0); th = rng.uniform(0, np.pi)
            R = int(np.ceil(a)) + 2; y0, y1, x0, x1 = max(0, int(cy) - R), min(size, int(cy) + R + 1), max(0, int(cx) - R), min(size, int(cx) + R + 1)
            yy, xx = np.mgrid[y0:y1, x0:x1]; u = (xx - cx) * np.cos(th) + (yy - cy) * np.sin(th); v = -(xx - cx) * np.sin(th) + (yy - cy) * np.cos(th)
            r = np.sqrt((u / a) ** 2 + (v / b) ** 2); alpha = np.clip((1 - r) * b, 0, 1)[..., None] * rng.uniform(0.75, 0.95)   # soft edge
            col = _COL[t] + rng.normal(0, 0.04, 3)
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - alpha) + col * alpha
            R = int(4 * sigma); y0, y1, x0, x1 = max(0, int(cy) - R), min(size, int(cy) + R + 2), max(0, int(cx) - R), min(size, int(cx) + R + 2)
            yy, xx = np.mgrid[y0:y1, x0:x1]; g = np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * sigma ** 2)); g /= g.sum()
            Dn[i, t, y0:y1, x0:x1] += g; Dn[i, 5, y0:y1, x0:x1] += g
        X[i] = img
    return (np.clip(X, 0, 1) * 255).round().astype(np.uint8), Dn


# ---------------------------------------------------------------- augmentation (on the device, per batch)
# Ruifrok-Johnston stain vectors, rows = haematoxylin, eosin, DAB (the matrix in skimage.color: rgb_from_hed)
RGB_FROM_HED = torch.tensor([[0.65, 0.70, 0.29], [0.07, 0.99, 0.11], [0.27, 0.57, 0.78]])
HED_FROM_RGB = torch.linalg.inv(RGB_FROM_HED)
_LOG_ADJ = float(np.log(1e-6))


def rgb2hed(x):
    """x (B, 3, H, W) in [0, 1] -> stain amounts (B, 3, H, W), as skimage.color.rgb2hed, except that negative stain
    amounts are NOT clipped to 0, so that hed2rgb(rgb2hed(x)) == x."""
    od = torch.log(x.clamp_min(1e-6)) / _LOG_ADJ
    return torch.einsum('bchw,cs->bshw', od, HED_FROM_RGB.to(x))


def hed2rgb(h):
    return torch.exp(torch.einsum('bshw,sc->bchw', h * _LOG_ADJ, RGB_FROM_HED.to(h))).clamp(0, 1)


def hed_jitter(x, f=JIT_F, o=JIT_O, factor=None, offset=None):
    """Each stain channel of each image is multiplied by a random factor in [1-f, 1+f] and shifted by a random offset
    in [-o, o] (skimage stain units; typical stain amounts are 0-0.15). factor/offset (B,3,1,1) can be given explicitly."""
    B = x.shape[0]
    if factor is None: factor = 1 + (torch.rand(B, 3, 1, 1, device=x.device) * 2 - 1) * f
    if offset is None: offset = (torch.rand(B, 3, 1, 1, device=x.device) * 2 - 1) * o
    return hed2rgb(rgb2hed(x) * factor + offset)


def check_jitter(dev='cpu'):
    """Unit check: jitter with factor 1 and offset 0 must give back the input."""
    x = torch.rand(4, 3, 32, 32, generator=torch.Generator().manual_seed(0)).to(dev)
    one, zero = torch.ones(4, 3, 1, 1, device=dev), torch.zeros(4, 3, 1, 1, device=dev)
    err = float((hed_jitter(x, factor=one, offset=zero) - x).abs().max())
    assert err < 1e-3, f'HED round trip error {err}'
    return err


def flip_rot(x, y):
    """One of the 8 flips/rotations per sample, the same for image x and target y (square tiles)."""
    z = torch.cat([x, y], 1); op = torch.randint(0, 8, (z.shape[0],), device=z.device); out = torch.empty_like(z)
    for k in range(8):
        sel = op == k
        if sel.any():
            zz = torch.rot90(z[sel], k % 4, (2, 3)); out[sel] = zz.flip(3) if k >= 4 else zz
    return out[:, :x.shape[1]], out[:, x.shape[1]:]


# ---------------------------------------------------------------- evaluation
def prep(Xb, dev):
    """uint8 (B, H, W, 3) array or tensor -> float (B, 3, H, W) in [0, 1] on the device."""
    return torch.as_tensor(Xb).to(dev).permute(0, 3, 1, 2).float() / 255


@torch.no_grad()
def predict(model, X, bs=64, T=None, maps=False):
    """Predicted counts (N, 6) for tiles X; with maps=True also the density maps (N, 6, H, W), already divided by SCALE."""
    dev = next(model.parameters()).device; was = model.training; model.eval(); C, M = [], []
    for i in range(0, len(X), bs):
        out = model(prep(X[i:i + bs], dev), T=T) / SCALE
        C.append(out.sum((2, 3)).cpu().numpy())
        if maps: M.append(out.cpu().numpy())
    model.train(was); C = np.concatenate(C)
    return (C, np.concatenate(M)) if maps else C


def count_metrics(pred, true, types=TYPES):
    """Per channel: mae = mean |pred - true| per tile; rel = sum|pred - true| / sum(true); mean_true; r = Pearson
    correlation of predicted and true counts over tiles (None if either is constant)."""
    out = {}
    for c, name in enumerate(types):
        p, t = pred[:, c].astype(np.float64), true[:, c].astype(np.float64); ae = np.abs(p - t)
        r = float(np.corrcoef(p, t)[0, 1]) if p.std() > 1e-9 and t.std() > 1e-9 else None
        out[name] = dict(mae=float(ae.mean()), rel=float(ae.sum() / t.sum()) if t.sum() > 0 else None, mean_true=float(t.mean()), r=r)
    return out


def true_counts(Dn, bs=256):
    return np.concatenate([np.asarray(Dn[i:i + bs]).sum((2, 3), dtype=np.float64) for i in range(0, len(Dn), bs)])


def evaluate(model, X, Dn, train_mean=None, T=None, types=TYPES):
    """{'model': per-channel metrics, 'baseline': the same for always predicting the training-mean count (6 numbers)}."""
    true = true_counts(Dn); res = {'model': count_metrics(predict(model, X, T=T), true, types)}
    if train_mean is not None:
        res['baseline'] = count_metrics(np.repeat(np.asarray(train_mean, np.float64)[None], len(true), 0), true, types)
    return res


def unique_stem(stem):
    """Never overwrite an earlier result: add _2, _3, ... if results/<stem>.json exists."""
    s, k = stem, 1
    while any(os.path.exists(p) for p in (f'{HERE}/results/{s}.json', f'{HERE}/results/{s}.png', f'{HERE}/runs/{s}.pt')):
        k += 1; s = f'{stem}_{k}'
    return s


def figure(model, X, Dn, path, seed=0):
    """8 test tiles in rows: image | true total density | predicted total density. 4 random tiles and the 4 with the
    largest absolute error in the total count."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    true = true_counts(Dn)[:, 5]; pred = predict(model, X)[:, 5]; worst = np.argsort(-np.abs(pred - true))[:4]
    rest = np.setdiff1d(np.arange(len(X)), worst); rnd = np.random.default_rng(seed).choice(rest, min(4, len(rest)), replace=False)
    sel = [(int(i), 'random') for i in rnd] + [(int(i), 'worst') for i in worst]
    _, maps = predict(model, np.stack([X[i] for i, _ in sel]), maps=True)
    fig, ax = plt.subplots(len(sel), 3, figsize=(7.5, 2.5 * len(sel)))
    for r, (i, kind) in enumerate(sel):
        t, p = np.asarray(Dn[i][5]), maps[r, 5]; vmax = max(float(t.max()), float(p.max()), 1e-6)
        ax[r, 0].imshow(X[i]); ax[r, 0].set_title(f'{kind} tile {i}', fontsize=9)
        ax[r, 1].imshow(t, cmap='magma', vmin=0, vmax=vmax); ax[r, 1].set_title(f'true: {true[i]:.1f} nuclei', fontsize=9)
        ax[r, 2].imshow(p, cmap='magma', vmin=0, vmax=vmax); ax[r, 2].set_title(f'predicted: {pred[i]:.1f}', fontsize=9)
        for a in ax[r]: a.axis('off')
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def make_model(dev=DEV):
    vol = Volume(D_, T_, seed=SEED, fast=bool(FAST))
    if MODEL == 'volume': return vol.to(dev)
    if MODEL == 'cnn': return PlainCNN(vol.nparams(), CNN_DEPTH, seed=SEED).to(dev)
    raise ValueError(f'MODEL={MODEL}')


# ---------------------------------------------------------------- training
def main():
    global TYPES
    os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)
    jit_err = check_jitter(DEV)
    if SYNTH:
        (Xtr, Dtr), (Xva, Dva), (Xte, Dte) = synthetic(SYNTH_N, 1000 + SEED), synthetic(200, 7001), synthetic(300, 7002)
    else:
        import data
        TYPES = list(data.TYPES)
        (Xtr, Dtr), (Xva, Dva), (Xte, Dte) = data.load('train'), data.load('val'), data.load('test')
    train_mean = true_counts(Dtr).mean(0)
    torch.manual_seed(SEED); model = make_model()
    cfg = dict(model=MODEL, D=D_, T=T_, seed=SEED, steps=STEPS, bs=BS, lr=LR, dev=DEV, jitter=JITTER, jit_f=JIT_F, jit_o=JIT_O,
               fast=FAST, synth=SYNTH, scale=SCALE, eval_every=EVAL_EVERY, tag=TAG, nparams=model.nparams(),
               cnn_depth=CNN_DEPTH if MODEL == 'cnn' else None, cnn_width=getattr(model, 'width', None),
               n_train=len(Xtr), n_val=len(Xva), n_test=len(Xte), train_mean=[float(v) for v in train_mean])
    print(json.dumps(cfg), flush=True); print(f'HED round-trip check: max error {jit_err:.1e}', flush=True)
    opt = torch.optim.Adam(model.parameters(), LR); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    Xt, Dt = torch.as_tensor(Xtr), torch.as_tensor(Dtr); g = torch.Generator().manual_seed(SEED)   # data stays in RAM; batches go to the device
    hist, run, t0, ok = [], [], time.time(), True
    for it in range(STEPS):
        idx = torch.randint(0, len(Xt), (BS,), generator=g)
        x, y = flip_rot(prep(Xt[idx], DEV), Dt[idx].to(DEV))
        if JITTER: x = hed_jitter(x)
        loss = Fn.mse_loss(model(x), SCALE * y)
        if not torch.isfinite(loss): print(f'step {it}: loss is not finite ({loss.item()}); stopping', flush=True); ok = False; break
        opt.zero_grad(); loss.backward(); opt.step(); sch.step(); run.append(loss.item())
        if (it + 1) % EVAL_EVERY == 0 or it + 1 == STEPS:
            ev = evaluate(model, Xva, Dva, train_mean, types=TYPES); m, b = ev['model'], ev['baseline']; tot = TYPES[-1]
            hist.append(dict(step=it + 1, train_loss=float(np.mean(run)), sec=round(time.time() - t0, 1), val=m)); run = []
            fr = lambda v: 'n/a' if v is None else f'{v:.3f}'
            print(f"step {it + 1:6d}  loss {hist[-1]['train_loss']:.4f}  val total: MAE {m[tot]['mae']:.2f} rel {fr(m[tot]['rel'])} r {fr(m[tot]['r'])}"
                  f"  (baseline rel {fr(b[tot]['rel'])})  types rel " + ' '.join(fr(m[t]['rel']) for t in TYPES[:-1])
                  + f"  {hist[-1]['sec']:.0f}s", flush=True)
    secs = time.time() - t0
    val, test = evaluate(model, Xva, Dva, train_mean, types=TYPES), evaluate(model, Xte, Dte, train_mean, types=TYPES)
    stem = unique_stem(f'count_{MODEL}_D{D_}_T{T_}_{SEED}{TAG}')
    torch.save(model.state_dict(), f'{HERE}/runs/{stem}.pt')
    json.dump(dict(config=cfg, finished=ok, seconds=round(secs, 1), nparams=model.nparams(), history=hist, val=val, test=test),
              open(f'{HERE}/results/{stem}.json', 'w'), indent=1)
    figure(model, Xte, Dte, f'{HERE}/results/{stem}.png', seed=SEED)
    print(f'--- test ({len(Xte)} tiles), {model.nparams()} weights, {secs:.0f}s; saved {stem}', flush=True)
    for t in TYPES:
        m, b = test['model'][t], test['baseline'][t]; fr = lambda v: 'n/a' if v is None else f'{v:.3f}'
        print(f"{t:13s} mean {m['mean_true']:6.2f}  MAE {m['mae']:6.2f} rel {fr(m['rel'])} r {fr(m['r'])}   |  train-mean baseline: MAE {b['mae']:6.2f} rel {fr(b['rel'])}", flush=True)


if __name__ == '__main__':
    main()
