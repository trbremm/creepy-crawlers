"""Chiasm test (vision/PLAN.md revision 2, step 3; owner "Yes" 2026-12-08 18:07). Bearing ("where is the brightest blob?") as a column stack
under the density rule (stack.py: links divided by density, density varied per batch, tested at 0.5-3x with jitter). Does one crossing
between two layers remove the handedness that broke the one-ring bearing eye on other eye sizes?
  ARM=one       one ring (the old bearing eye, now density-averaged)
  ARM=mirpair   one ring run as a mirror pair (the ring on the scene + the ring on the reflected scene, read back reflected): the reference
  ARM=stack     two layers, own part each, layer 1 hears layer 0's same column one tick late (relay port), no crossing
  ARM=chiasm    the same, but layer 1 is laid out as the mirror image of its part (the crossing)
  ARM=tied      chiasm with ONE part: layer 1 is layer 0's part, mirrored
  SEED=s ARM=a python chiasm.py  -> runs/chi_<arm>_s<s>[_l1].pt, results/chi_<arm>_s<s>.json
Trained at N = 12; tested at N = 6-32, densities 0.5-3, 1 and 2 blobs; reports median error, share within 15 deg and the signed mean error
(handedness shows as a bias that grows off the trained size)."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, bearing as BE
ARM, SEED = os.environ.get('ARM', 'chiasm'), int(os.environ.get('SEED', '1'))
STEPS, CURR = int(os.environ.get('STEPS', '3000')), int(os.environ.get('CURR', '500'))
MSENV = os.environ.get('MS', '')
if MSENV: SK.MS_TRAIN = [float(v) for v in MSENV.split(',')]
N, BATCH, T = 12, 32, 80


def eye(ps, n, m, rng, jitter=None):
    """-> function x [B, T, n] -> top-layer read-outs [B, T, n]"""
    if ARM in ('one', 'mirpair'):
        S = SK.Stack([ps[0]], n, m, rng, jitter=jitter)
        if ARM == 'one': return lambda x: S.run(x[..., None], noise)[:, :, 0]
        mi = E.mirror_idx(n)
        return lambda x: 0.5 * (S.run(x[..., None], noise)[:, :, 0] + S.run(x[:, :, mi][..., None], noise)[:, :, 0][:, :, mi])
    Ps = [ps[0], ps[0]] if ARM == 'tied' else ps
    S = SK.Stack(Ps, n, m, rng, ports=[False, True], jitter=jitter, mirror=[False, ARM in ('chiasm', 'tied')])
    return lambda x: S.run(x[..., None], noise)[:, :, 1]


noise = 0.0


def main():
    global noise
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 59)
    nets = [E.Part(SEED)] + ([E.Part(SEED + 300)] if ARM in ('stack', 'chiasm') else [])
    opt = torch.optim.Adam([q for n_ in nets for q in n_.parameters()], lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(SK.MS_TRAIN)); noise = E.W2.NOISE
        x, y, _, _, fresh, _ = BE.scenes(BATCH, T, N, rng); out = eye([n_.params() for n_ in nets], N, m, rng)(x); mk = (1 - fresh)[..., None]
        loss = (((out - y) ** 2) * mk).sum() / (mk.sum() * N); opt.zero_grad(); loss.backward()
        torch.nn.utils.clip_grad_norm_([q for n_ in nets for q in n_.parameters()], 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'chi {ARM} s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    for k, n_ in enumerate(nets): E.save(n_, f'chi_{ARM}_s{SEED}' + ('_l1' if k else ''))
    ps = [n_.params(True) for n_ in nets]; noise = 0.0; ev = {}
    with torch.no_grad():
        for m in SK.MS_TEST:
            for n in (6, 8, 12, 16, 24, 32):
                for nb in (1, 2):
                    rng2 = np.random.default_rng(1000 * n + nb + int(10 * m)); x, y, th, s, _, _ = BE.scenes(48, 60, n, rng2, hold=(60, 61), fixed_n=nb)
                    a = E.arrow(eye(ps, n, m, rng2, jitter=True)(x))[:, 30:]; th, s = th[:, 30:], s[:, 30:]
                    e = E.angdiff(torch.atan2(a[..., 1], a[..., 0]), th) * 180 / math.pi
                    ev[f'm{m:g}_N{n}_b{nb}'] = dict(err_med=float(e.abs().median()), within15=float((e.abs() < 15).float().mean()), bias=float(e.mean()),
                                                     len_over_s=float((a.norm(dim=-1) / s.clamp(min=1e-3)).median()))
    for k, v in ev.items(): print(f'chi {ARM} s{SEED}', k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(arm=ARM, seed=SEED, steps=STEPS, curr=CURR, ms_train=SK.MS_TRAIN, hist=hist, test=ev, minutes=(time.time() - t0) / 60),
              open(f'{HERE}/results/chi_{ARM}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
