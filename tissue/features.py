"""Stage 2 features: everything a read-out may see about a Kather patch, computed once and cached.
From a counter's density maps (C channels, 224x224), for each channel:
  - the overall count (sum of the map);
  - counts in square windows of side 2r for r in RADII (windows slide with stride r/2 and stay inside the patch),
    summarised over window positions by mean, std and the 10/50/90% quantiles.
  => C * (1 + 5 * len(RADII)) features, ordered [channel][overall, then radius-major, stat-minor]. NAMES(C) lists them.
Colour-only features (no counter): mean and std of R,G,B and of the H,E,D stain amounts (12) + an 8-bin histogram per RGB channel (24) = 36.
Counters: a trained/untrained volume.Volume or PlainCNN state (6 channels), or the haematoxylin blob detector (1 channel:
each detected peak becomes a Gaussian of sigma 2 px summing to 1, so its map is comparable to a learned total map).
Run: python features.py <name> <spec>   with spec = path to a .pt in runs/, 'random:<seed>' (untrained Volume), 'hed', or 'colour'
  -> <VOLNET_DATA>/cache/feat_<name>.npz with pool (4500, F), val (7180, F), names."""
import os, sys, json
import numpy as np, torch, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import data
RADII = (4, 8, 16, 32, 64); STATS = ('mean', 'std', 'q10', 'q50', 'q90')
DEV = os.environ.get('DEV', 'cuda' if torch.cuda.is_available() else 'cpu')


def NAMES(channels):
    return [f'{c}:{n}' for c in channels for n in ['count'] + [f'r{r}:{s}' for r in RADII for s in STATS]]


@torch.no_grad()
def window_feats(M):
    """M (B,C,H,W) density maps -> (B, C, 1 + 5*len(RADII)) features."""
    B, C = M.shape[:2]; out = [M.sum((2, 3))[..., None]]
    for r in RADII:
        k = 2 * r; w = Fn.avg_pool2d(M, k, stride=max(1, r // 2)) * (k * k)        # counts per window, (B,C,h,w)
        w = w.flatten(2); q = torch.quantile(w, torch.tensor([0.1, 0.5, 0.9], device=M.device), dim=2)   # (3,B,C)
        out += [w.mean(2, keepdim=True), w.std(2, keepdim=True), q.permute(1, 2, 0)]
    return torch.cat(out, 2)


def model_maps(spec):
    """-> function X uint8 (B,H,W,3) -> density maps tensor (B,C,H,W) on DEV, and the channel names."""
    from volume import Volume, PlainCNN
    import count as CT
    if spec == 'hed':
        import hed_baseline as HB
        P = json.load(open(f'{HERE}/results/hed_baseline.json'))['params']; g = torch.arange(-8, 9).float()
        ker = torch.exp(-(g[:, None] ** 2 + g[None] ** 2) / (2 * data.SIGMA ** 2)); ker = (ker / ker.sum())[None, None].to(DEV)

        def f(X):
            imp = np.zeros((len(X), 1) + X.shape[1:3], np.float32)
            for i, h in enumerate(HB.hema(X, P['s'])):
                pk = HB.peaks(h, P['thr'], P['min_dist']); imp[i, 0, pk[:, 0], pk[:, 1]] = 1
            return Fn.conv2d(torch.from_numpy(imp).to(DEV), ker, padding=8)
        return f, ['total']
    if spec.startswith('random:'):
        m = Volume(int(os.environ.get('D', '16')), int(os.environ.get('T', '12')), seed=1000 + int(spec.split(':')[1]), fast=True)
    else:
        cfg = json.load(open(spec.replace('runs', 'results').replace('.pt', '.json')))['config']
        vol = Volume(cfg['D'], cfg['T'], seed=0, fast=True)
        m = vol if cfg['model'] == 'volume' else PlainCNN(vol.nparams(), cfg['cnn_depth'], seed=0)
        m.load_state_dict(torch.load(spec, map_location='cpu'))
    m = m.to(DEV).eval()
    return (lambda X: m(CT.prep(X, DEV)) / CT.SCALE), list(data.TYPES)


def colour_feats(X):
    from skimage.color import rgb2hed
    out = []
    for x in X:
        f = x.reshape(-1, 3).astype(np.float32) / 255; h = rgb2hed(x).reshape(-1, 3)
        hist = np.concatenate([np.histogram(f[:, c], bins=8, range=(0, 1))[0] / len(f) for c in range(3)])
        out.append(np.concatenate([f.mean(0), f.std(0), h.mean(0), h.std(0), hist]))
    names = [f'{s}_{c}' for s in ('mean', 'std') for c in 'RGB'] + [f'{s}_{c}' for s in ('mean', 'std') for c in 'HED'] + [f'hist_{c}{b}' for c in 'RGB' for b in range(8)]
    return np.array(out, np.float32), names


@torch.no_grad()
def compute(spec, X, bs=32):
    if spec == 'colour': return colour_feats(X)
    f, ch = model_maps(spec); out = []
    for i in range(0, len(X), bs): out.append(window_feats(f(X[i:i + bs])).flatten(1).cpu().numpy())
    return np.concatenate(out), NAMES(ch)


if __name__ == '__main__':
    name, spec = sys.argv[1], sys.argv[2]
    path = os.path.join(data.CACHE, f'feat_{name}.npz'); assert not os.path.exists(path), f'{path} exists'
    res = {}
    for which in ('pool', 'val'):
        X, y = data.kather(which); F, names = compute(spec, X); res[which] = F; res[which + '_y'] = y
        print(name, which, F.shape, 'finite', bool(np.isfinite(F).all()), flush=True)
    np.savez(path, names=np.array(names), spec=spec, **res); print('wrote', path)
