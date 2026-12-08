"""Steer part (vision/PLAN.md, "How they combine"): the eye's arrow -> the bug's steer line. A small ribbon volume like bug/seek.py
(leg.Part, 2 slices x 16 points), 2 input channels (m_x, m_y of the arrow, body frame: x ahead, y left), 1 read-out (s > 0 = turn left).
Teacher, with theta = atan2(m_y, m_x), L = |m|, g = min(1, L / 0.15):
   turn = clip(2 sin theta, -1, 1) when the target is ahead (cos theta >= 0), else full turn to its side (sign sin theta);
   s = g * turn + 0.3 (1 - g)   (when nothing is seen, the slow left search turn of the old seek part).
Taught on random arrow sequences (bearing and length as steps and ramps, often weak or empty), so it must follow its current input.
  SEED=1 python steer.py             -> runs/steer_s<seed>.pt, results/steer_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'bug'))
import eye as E, cord
V = E.V
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2000'))
NSLICE, T = 2, 100


def teacher(m):
    th = torch.atan2(m[..., 1], m[..., 0]); L = m.norm(dim=-1); g = torch.clamp(L / 0.15, max=1.0)
    turn = torch.where(torch.cos(th) >= 0, torch.clamp(2 * torch.sin(th), -1, 1), torch.where(torch.sin(th) >= 0, torch.ones_like(th), -torch.ones_like(th)))
    return g * turn + 0.3 * (1 - g)


def arrows(B, T, rng):
    th = math.pi * cord.line(B, T, rng).numpy(); L = (cord.line(B, T, rng).numpy() + 1) / 2
    dim = rng.random((B, 1)) < 0.4; L = np.where(dim, L * 0.25, L); off = rng.random((B, T)) < 0.03; L = np.where(off, 0, L)
    for i in np.where(rng.random(B) < 0.4)[0]:
        t0 = int(rng.integers(0, T)); L[i, t0:t0 + int(rng.integers(10, 61))] = 0
    m = np.stack([L * np.cos(th), L * np.sin(th)], -1) + 0.02 * rng.standard_normal((B, T, 2))
    return torch.tensor(m, dtype=torch.float32)


def run(p, m, noise=0.0):
    R = V.Ribbon([p], [0] * NSLICE, B=m.shape[0]); return torch.stack([R.step(m[:, t][:, None].expand(-1, NSLICE, -1), noise)[:, -1, 0] for t in range(m.shape[1])], 1)


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 59); net = E.Part(SEED, 2, 1); opt = torch.optim.Adam(net.parameters(), lr=0.01); t0 = time.time(); hist = []
    for step in range(1, STEPS + 1):
        m = arrows(64, T, rng); y = teacher(m); out = run(net.params(), m, V.W2.NOISE)
        loss = ((out[:, 5:] - y[:, 5:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'steer s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'steer_s{SEED}'); p = net.params(True)
    with torch.no_grad():
        m = arrows(256, 400, np.random.default_rng(999)); y = teacher(m); out = run(p, m)
        rmse = float(torch.sqrt(((out[:, 5:] - y[:, 5:]) ** 2).mean())); big = y[:, 5:].abs() > 0.2
        sign = float(((out[:, 5:] > 0) == (y[:, 5:] > 0))[big].float().mean()); dark = float(run(p, torch.zeros(1, 200, 2))[0, -1])
    print(f'steer s{SEED} test (400 ticks, 4x trained): RMSE {rmse:.3f}, turn direction agrees {sign:.3f} (|teacher| > 0.2); output in the dark {dark:.3f} (teacher 0.3)', flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, hist=hist, test=dict(rmse=rmse, sign=sign, dark=dark)), open(f'{HERE}/results/steer_s{SEED}.json', 'w'), indent=1)


def load(seed): return E.load(f'steer_s{seed}', seed, 2, 1)


if __name__ == '__main__':
    main()
