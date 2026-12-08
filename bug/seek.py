"""Seek part (bug/, LOG 2026-12-08 06:05): two food eyes -> the steer line. A small ribbon volume (leg.Part, 2 slices x 16 points,
2 inputs, 1 read-out). Eyes as walk/forage.py: 45 degrees left / right, see within SEE = 15 m, brightness = max over items of
(1 - distance / SEE) * max(0, cos(angle to the eye's axis)). Teacher: s = clip(2.5 (L - R) + 0.3 max(0, 1 - 10 (L + R)), -1, 1):
turn toward the brighter eye; when nothing is seen, a slow left search turn. s > 0 = turn left.
Taught on random eye sequences (slow steps, ramps and flicker, mostly dim), so the part must follow its current input (no latching).
  SEED=1 python seek.py          -> runs/seek_s<seed>.pt, results/seek_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vol as V, leg, cord
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2000'))
NSLICE, T = 2, 100
DARK = float(os.environ.get('DARK', '0')); SUF = os.environ.get('SUF', '')   # v1 (first runs): DARK=0; v2: DARK=0.5 SUF=_dark
SEE, EYES = 15.0, np.deg2rad([45.0, -45.0])


def teacher(L, R):
    return np.clip(2.5 * (L - R) + 0.3 * np.maximum(0, 1 - 10 * (L + R)), -1, 1) if isinstance(L, np.ndarray) else \
        torch.clamp(2.5 * (L - R) + 0.3 * torch.clamp(1 - 10 * (L + R), min=0), -1, 1)


def eyes_seq(B, T, rng):
    a = (cord.line(B, T, rng).numpy() + 1) / 2; b = (cord.line(B, T, rng).numpy() + 1) / 2
    dim = rng.random((B, 1)) < 0.5; a = np.where(dim, a * 0.15, a); b = np.where(dim, b * 0.15, b)
    off = rng.random((B, T)) < 0.03; a = np.where(off, 0, a); b = np.where(off, 0, b)
    if DARK:                                                   # v2: dark stretches of 10-60 ticks in a DARK share of the sequences (the arena is often dark)
        for i in np.where(rng.random(B) < DARK)[0]:
            t0 = int(rng.integers(0, T)); a[i, t0:t0 + int(rng.integers(10, 61))] = 0; b[i, t0:t0 + int(rng.integers(10, 61))] = 0
    return torch.tensor(np.stack([a, b], -1), dtype=torch.float32)


def run(p, x, noise=0.0):
    R = V.Ribbon([p], [0] * NSLICE, B=x.shape[0]); return torch.stack([R.step(x[:, t][:, None].expand(-1, NSLICE, -1), noise)[:, -1, 0] for t in range(x.shape[1])], 1)


def eyes(head, th, food):
    """head (2,), heading th, food (n, 2) -> brightness of the left and right eyes"""
    d = food - head; dist = np.hypot(d[:, 0], d[:, 1]); ang = np.arctan2(d[:, 1], d[:, 0]) - th
    return np.array([float(np.max(np.clip(1 - dist / SEE, 0, None) * np.clip(np.cos(ang - e), 0, None), initial=0.0)) for e in EYES])


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 11); net = leg.Part(SEED, 2, 1); opt = torch.optim.Adam(net.parameters(), lr=0.01); t0 = time.time(); hist = []
    for step in range(1, STEPS + 1):
        x = eyes_seq(64, T, rng); y = teacher(x[..., 0], x[..., 1]); out = run(net.params(), x, V.W2.NOISE)
        loss = ((out[:, 5:] - y[:, 5:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'seek s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/seek_s{SEED}{SUF}.pt'); p = net.params(True)
    with torch.no_grad():
        x = eyes_seq(256, 400, np.random.default_rng(999)); y = teacher(x[..., 0], x[..., 1]); out = run(p, x)
        rmse = float(torch.sqrt(((out[:, 5:] - y[:, 5:]) ** 2).mean())); sign = float(((out[:, 5:] > 0) == (y[:, 5:] > 0)).float().mean())
        dark = float(run(p, torch.zeros(1, 200, 2))[0, -1])
    print(f'seek s{SEED} test (400 ticks, 4x trained): RMSE {rmse:.3f}, turn direction agrees {sign:.3f}; output in the dark {dark:.3f} (teacher 0.3)', flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, hist=hist, test=dict(rmse=rmse, sign=sign, dark=dark)), open(f'{HERE}/results/seek_s{SEED}{SUF}.json', 'w'), indent=1)


def load(seed, suf=SUF):
    net = leg.Part(seed, 2, 1); net.load_state_dict(torch.load(f'{HERE}/runs/seek_s{seed}{suf}.pt', map_location='cpu')['state']); return net.params(True)


if __name__ == '__main__':
    main()
