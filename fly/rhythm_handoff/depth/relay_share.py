"""Two wants on one learned path: temporal quadrature carriers through a frozen shelf relay chain (verifier claude:ehv4m6).

The hand Pascal tree of the lead is replaced by a trained, density-averaged shelf part: the cord relay (relay_avg_s1..3, DenseStrip,
norm=True) or the field relay (frelay_L1H3_s1..4, CloudStrip). One scalar mixture g (a cos(2 pi t/P) + b cos(2 pi t/P - phi)) enters the
head field slice; the tail slice's arrow x is read n ticks later. The stream runs continuously (no reset between windows of P ticks).

Receiver per built copy (fixed, no training of the path): for each window, project the tail output onto cos and sin of the period
(two numbers), then a 2x2 map fitted by least squares on a separate calibration stream of random wants (the channel's gain and phase).
Arms: same (phi = 0), quarter (phi = 90 deg), unknown (phi random per window, receiver calibrated at 90 deg), separate (two chains).
Score per window: leak = decoded pair - decoded solo (same built copy, one want alone), error = decoded pair - true want.

  python relay_share.py   -> relay_share.json  (env PARTS, MS, PERIODS, NSL, DRAWS to narrow)"""
import os, sys, json, time
from pathlib import Path
import numpy as np, torch
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
for p in (ROOT / 'library', ROOT / 'bug'): sys.path.insert(0, str(p))
torch.set_num_threads(1)
import density as DN, fieldpart as FP, lib

PARTS = os.environ.get('PARTS', 'relay_avg_s1,relay_avg_s2,relay_avg_s3,frelay_L1H3_s1,frelay_L1H3_s2,frelay_L1H3_s3,frelay_L1H3_s4').split(',')
MS = [float(v) for v in os.environ.get('MS', '0.5,1,2,3').split(',')]
PERIODS = [int(v) for v in os.environ.get('PERIODS', '8,16,32').split(',')]
NSL = [int(v) for v in os.environ.get('NSL', '4,12').split(',')]
DRAWS = int(os.environ.get('DRAWS', '3')); GAIN = 0.4; W = 40; B = 64

def build(name, n, m, seed):
    rng = np.random.default_rng(seed)
    if name.startswith('frelay'):
        fp = FP.load(name); return FP.CloudStrip([None] + [fp] * n, m, rng)
    return DN.DenseStrip([None] + [lib.load(name)] * n, m, True, rng)

@torch.no_grad()
def stream(st, x):
    """x [B, T] head values -> tail arrow x [B, T]"""
    h = st.zeros(x.shape[0]); out = []
    z = torch.zeros(x.shape[0])
    for t in range(x.shape[1]):
        h, ar = st.step(h, torch.stack([x[:, t], z], 1)[:, None]); out.append(ar[:, -1, 0])
    return torch.stack(out, 1).numpy()

def carriers(P, phi):
    """phi [B, W] -> two carriers [B, W*P]"""
    t = np.arange(W * P); w = 2 * np.pi * t / P
    ph = np.repeat(phi, P, axis=1)
    return np.cos(w)[None].repeat(phi.shape[0], 0), np.cos(w - ph)

def features(y, P, lag):
    """tail [B, T] -> per window (cos, sin) projections [B, W-1, 2], read lag ticks late (first window skipped)"""
    t = np.arange(W * P); w = 2 * np.pi * (t - lag) / P
    seg = y[:, lag + P: lag + W * P]; tt = w[lag + P: lag + W * P]
    n = (W - 1) * P - lag; seg, tt = seg[:, : (n // P) * P], tt[: (n // P) * P]
    k = seg.shape[1] // P
    c = (seg * np.cos(tt)).reshape(-1, k, P).mean(-1) * 2; s = (seg * np.sin(tt)).reshape(-1, k, P).mean(-1) * 2
    return np.stack([c, s], -1)

def run_arm(st, P, lag, u, phi, st2=None):
    a, b = u[..., 0], u[..., 1]
    cA, cB = carriers(P, phi)
    rep = lambda v: np.repeat(v, P, axis=1)
    xa, xb = GAIN * rep(a) * cA, GAIN * rep(b) * cB
    T = lambda v: torch.tensor(v, dtype=torch.float32)
    ya, yb = stream(st, T(xa)), stream(st2 or st, T(xb))
    if st2 is None: yp = stream(st, T(xa + xb)); fp = features(yp, P, lag)
    else: fp = (features(ya, P, lag), features(yb, P, lag))
    return fp, features(ya, P, lag), features(yb, P, lag)

def main():
    out = []; t0 = time.time()
    for name in PARTS:
        for n in NSL:
            for m in MS:
                for d in range(DRAWS):
                    seed = 1000 * d + int(10 * m) + 7 * n
                    st = build(name, n, m, seed); st2 = build(name, n, m, seed + 500)
                    for P in PERIODS:
                        lag = n
                        rng = np.random.default_rng(31 + d)
                        ucal, utest = rng.uniform(-1, 1, (B, W, 2)), rng.uniform(-1, 1, (B, W, 2))
                        for arm in ['same', 'quarter', 'unknown', 'separate']:
                            ph_cal = np.full((B, W), 0.0 if arm == 'same' else np.pi / 2)
                            ph_test = rng.uniform(0, np.pi, (B, W)) if arm == 'unknown' else ph_cal
                            s2 = st2 if arm == 'separate' else None
                            def decoder(u, ph):
                                fp, fa, fb = run_arm(st, P, lag, u, ph, s2)
                                return fp, fa, fb
                            fp, _, _ = decoder(ucal, ph_cal)
                            k = fp[0].shape[1] if arm == 'separate' else fp.shape[1]
                            ytr = ucal[:, 1:1 + k].reshape(-1, 2)
                            if arm == 'separate':
                                Ma = np.linalg.lstsq(fp[0].reshape(-1, 2), ytr[:, 0], rcond=None)[0]; Mb = np.linalg.lstsq(fp[1].reshape(-1, 2), ytr[:, 1], rcond=None)[0]
                                dec = lambda f: np.stack([f[0].reshape(-1, 2) @ Ma, f[1].reshape(-1, 2) @ Mb], 1)
                            else:
                                Mx = np.linalg.lstsq(fp.reshape(-1, 2), ytr, rcond=None)[0]; dec = lambda f: f.reshape(-1, 2) @ Mx
                            fp, fa, fb = decoder(utest, ph_test)
                            y = utest[:, 1:1 + k].reshape(-1, 2)
                            pair = dec(fp)
                            if arm == 'separate': solo = pair
                            else: solo = np.stack([dec(fa)[:, 0], dec(fb)[:, 1]], 1)
                            leak = np.sqrt(np.mean((pair - solo) ** 2, 0)); err = np.sqrt(np.mean((pair - y) ** 2, 0))
                            hits = (pair[:, 0] - pair[:, 1]) * np.sign(y[:, 0] - y[:, 1])
                            r = dict(part=name, n=n, m=m, draw=d, period=P, arm=arm, leak=float(leak.max()), error=float(err.max()),
                                     choice=float(np.mean((hits > 0) + .5 * (hits == 0))), passed=bool(err.max() < .15 and leak.max() < .08))
                            out.append(r)
                    print(name, n, m, d, f'{time.time() - t0:.0f}s', [(r['period'], r['arm'], round(r['leak'], 3), round(r['error'], 3)) for r in out[-12:] if r['arm'] in ('quarter', 'separate')], flush=True)
                Path(HERE / os.environ.get('OUT', 'relay_share.json')).write_text(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
