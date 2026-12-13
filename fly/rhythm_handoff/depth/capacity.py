"""How many wants can one cord carry? (claude:ehv4m6, 2026-12-13; owner: "is that a tool? for what, where, when")

K wants ride one scalar on carriers that are perpendicular over a 32-tick window: cos and sin of harmonics 1, 2, 3 (periods 32, 16,
10.7, 8, 6.4, 5.3 ticks: harmonics 1-6). K = 1, 2, 4, 6, 8, 12. A fixed power budget: per-want gain 0.4 sqrt(2/K), so the mixture stays in the relay's range whatever K.
The mixture enters a frozen 12-slice relay chain (shelf cord relay relay_avg_s1-3, wave relay wrelay_avg_s1-3), streamed without reset.
Receiver per built copy: project each window onto the 2K carrier functions, then a K-by-2K map fitted on a calibration stream.
Control: K separate cords, one want each at the same per-want gain (what sharing must match).
Score per run: worst-want RMS error over 256 windows x 32 streams; pass if < .15. Densities 0.5, 1, 2, 3 x 2 placements.
  python capacity.py -> capacity.json   (env PARTS, KS)"""
import os, sys, json, time
from pathlib import Path
import numpy as np, torch
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from relay_share import build, stream

PARTS = os.environ.get('PARTS', 'relay_avg_s1,relay_avg_s2,relay_avg_s3,wrelay_avg_s1,wrelay_avg_s2,wrelay_avg_s3').split(',')
KS = [int(v) for v in os.environ.get('KS', '1,2,4,6').split(',')]
P, W, B, N = 32, 24, 32, 12

def basis(K):
    t = np.arange(P); out = []
    for h in range(1, 7):
        out += [np.cos(2 * np.pi * h * t / P), np.sin(2 * np.pi * h * t / P)]
    return np.stack(out[:K])                                    # [K, P]

def send(u, K):
    g = 0.4 * np.sqrt(2 / K); c = basis(K)                       # u [B, W, K]
    return g * np.einsum('bwk,kp->bwp', u, c).reshape(u.shape[0], -1)

def feats(y, K, lag):
    seg = y[:, lag + P: lag + (W - 1) * P].reshape(y.shape[0], W - 2, P)
    return np.einsum('bwp,kp->bwk', seg, basis(12)[:2 * ((K + 1) // 2)]) * 2 / P

def run(st, u, K):
    return feats(stream(st, torch.tensor(send(u, K), dtype=torch.float32)), K, N)

def main():
    out = []; t0 = time.time()
    for name in PARTS:
        for m in [0.5, 1, 2, 3]:
            for d in range(2):
                st = build(name, N, m, 4000 + 100 * d + int(10 * m))
                for K in KS:
                    rng = np.random.default_rng(77 + d); ucal, ute = rng.uniform(-1, 1, (B, W, K)), rng.uniform(-1, 1, (B, W, K))
                    fc = run(st, ucal, K); M = np.linalg.lstsq(fc.reshape(-1, fc.shape[-1]), ucal[:, 1:-1].reshape(-1, K), rcond=None)[0]
                    pred = run(st, ute, K).reshape(-1, fc.shape[-1]) @ M; y = ute[:, 1:-1].reshape(-1, K)
                    err = np.sqrt(np.mean((pred - y) ** 2, 0))
                    # control: each want on its own cord (same per-want gain, its own carrier), K cords
                    sep = []
                    for k in range(K):
                        uk = np.zeros_like(ucal); uk[..., k] = ucal[..., k]; fk = run(st, uk, K); Mk = np.linalg.lstsq(fk.reshape(-1, fk.shape[-1]), ucal[:, 1:-1, k].reshape(-1), rcond=None)[0]
                        vk = np.zeros_like(ute); vk[..., k] = ute[..., k]; pk = run(st, vk, K).reshape(-1, fk.shape[-1]) @ Mk
                        sep.append(np.sqrt(np.mean((pk - ute[:, 1:-1, k].reshape(-1)) ** 2)))
                    out.append(dict(part=name, m=m, draw=d, K=K, worst=float(err.max()), mean=float(err.mean()), sep_worst=float(max(sep)),
                                    passed=bool(err.max() < .15), sep_passed=bool(max(sep) < .15)))
                print(name, m, d, [(r['K'], round(r['worst'], 3), round(r['sep_worst'], 3)) for r in out[-len(KS):]], f'{time.time() - t0:.0f}s', flush=True)
        Path(HERE / os.environ.get('OUT', 'capacity.json')).write_text(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
