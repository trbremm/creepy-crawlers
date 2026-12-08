"""Lamina school (vision/PLAN.md, revision 2, step 1): the first layer of the column stack reports CHANGE.
The eye ring (eye.py: one shared slice part per ommatidium, ring closed; brightness only, no hand-made high-pass input) is trained so that
each column's read-out is its own brightness change since the last tick, o_i(t) = 4 (b_i(t) - b_i(t-1)) clipped to [-1, 1].
Scenes: half bearing scenes (drifting blobs that appear and vanish, bearing.py) and half motion scenes (textures turning, motion.py).
Tests (never trained): the same kinds at N = 6-32, plus FLICKER (the whole eye steps between two brightness levels at random times) and
STILL (a fixed texture: the output must be 0).
  SEED=1 python lamina.py          -> runs/lamina_s<seed>.pt, results/lamina_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, bearing as BR, motion as MO
SEED, STEPS, NTRAIN = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2000')), int(os.environ.get('N', '12'))
BATCH, T = 32, 80


def target(x):
    d = torch.cat([torch.zeros_like(x[:, :1]), x[:, 1:] - x[:, :-1]], 1); return torch.clamp(4 * d, -1, 1)


def scenes(B, T, N, rng, kind='mix'):
    if kind == 'mix':
        a = BR.scenes(B // 2, T, N, rng)[0]; b = MO.scenes(B - B // 2, T, N, rng)[0]; return torch.cat([a, b], 0)
    if kind == 'bearing': return BR.scenes(B, T, N, rng)[0]
    if kind == 'motion': return MO.scenes(B, T, N, rng)[0]
    if kind == 'flicker':
        lv = np.zeros((B, T), np.float32)
        for b in range(B):
            t, v = 0, rng.uniform(0.2, 0.8)
            while t < T: h = int(rng.integers(3, 20)); lv[b, t:t + h] = v; t += h; v = rng.uniform(0.2, 0.8)
        return torch.tensor(lv)[:, :, None].expand(B, T, N).clone() + 0.02 * torch.randn(B, T, N)
    if kind == 'still':
        x = MO.scenes(B, T, N, rng)[0][:, :1].expand(B, T, N).clone(); return x
    raise ValueError(kind)


def train():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 71); net = E.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x = scenes(BATCH, T, NTRAIN, rng); y = target(x); out = E.run(net.params(), x, E.W2.NOISE, mirror=0)
        loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'lamina s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'lamina_s{SEED}'); return net.params(True), hist, time.time() - t0


@torch.no_grad()
def score(p, N, kind, rng, B=64, T=120):
    x = scenes(B, T, N, rng, kind); y = target(x)[:, 5:]; o = E.run(p, x, mirror=0)[:, 5:]
    r = dict(rmse=float(torch.sqrt(((o - y) ** 2).mean())))
    if kind == 'still': r['mean_abs'] = float(o.abs().mean()); return r
    big = y.abs() > 0.1; r['corr'] = float(np.corrcoef(o.flatten().numpy(), y.flatten().numpy())[0, 1]); r['sign'] = float(((o > 0) == (y > 0))[big].float().mean())
    return r


def tests(p):
    return {f'N{N}_{k}': score(p, N, k, np.random.default_rng(31 * N + len(k))) for N in (6, 8, 12, 16, 24, 32) for k in ('bearing', 'motion', 'flicker', 'still')}


def main():
    p, hist, sec = train(); ev = tests(p)
    for k, v in ev.items(): print(f'lamina s{SEED}', k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, n_train=NTRAIN, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/lamina_s{SEED}.json', 'w'), indent=1)


def load(seed): return E.load(f'lamina_s{seed}', seed)


if __name__ == '__main__':
    main()
