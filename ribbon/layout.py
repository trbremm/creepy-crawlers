"""Designed starting layouts instead of random ones (owner, 2026-12-07: "what if instead of random weights we start with specific neuron
distributions as seeds?").   LAYOUT=<spread|surface|clusters|axis|seed<k>> SEED=1 python layout.py -> runs/layout_<layout>_s<seed>.pt, results/...json
Task: the inverted carry with one half-turn seam (twistadd.py / seamfun.py MARK=half FUN=not), 8 bits, 4,000 steps; then the kit test.
Until now SEED fixed both where the 16 points start and the starting weights. Here the points start where LAYOUT says and only the weights
come from SEED (positions are still learned afterwards, as before). Layouts (radius as a share of the cylinder's, height within the slice):
  spread   - sunflower spiral: radius sqrt((i+.5)/16) * .95, angle i x golden angle; heights spread evenly in shuffled order
  surface  - 12 on a ring at radius .9, evenly round; 4 inside at radius .3
  clusters - 4 tight groups of 4 at radius .6, a quarter turn apart (spread .08)
  axis     - all 16 within radius .3
  seed<k>  - the random starting layout of seed k (swap test: layout of one seed, weights of another)
Note: the radius is stored through a sigmoid (LOG 11:33): points at .9 move outward only slowly. Kept as in all earlier runs, for comparison."""
import os, sys, json, time, math
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'; os.environ['MARK'] = 'half'; os.environ['FUN'] = 'not'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA, seamfun as SF
K = W2.K; LAYOUT = os.environ.get('LAYOUT', 'spread')


def layout(name):
    i = np.arange(K)
    if name == 'spread': r, th, z = np.sqrt((i + .5) / K) * .95, i * math.pi * (3 - math.sqrt(5)), ((i * 7) % K + .5) / K
    elif name == 'surface': r = np.r_[np.full(12, .9), np.full(4, .3)]; th = np.r_[np.arange(12) * 2 * math.pi / 12, np.arange(4) * math.pi / 2 + math.pi / 4]; z = ((i * 7) % K + .5) / K
    elif name == 'clusters':
        g = np.random.default_rng(0); c = np.repeat(np.arange(4), 4); x = .6 * np.cos(c * math.pi / 2) + g.normal(0, .08, K); y = .6 * np.sin(c * math.pi / 2) + g.normal(0, .08, K)
        r, th, z = np.hypot(x, y), np.arctan2(y, x), ((i * 7) % K + .5) / K
    elif name == 'axis': r, th, z = np.sqrt((i + .5) / K) * .3, i * math.pi * (3 - math.sqrt(5)), ((i * 7) % K + .5) / K
    elif name.startswith('seed'):
        v = W2.Vol(int(name[4:])); return v.r_raw.detach().clone(), v.th.detach().clone(), v.z_raw.detach().clone()
    r, z = np.clip(r, .05, .95), np.clip(z, .02, .98); t = lambda a: torch.tensor(a, dtype=torch.float32)
    return t(np.log(r / (1 - r))), t(th % (2 * math.pi)), t(np.log(z / (1 - z)))


if __name__ == '__main__':
    NAME = f'layout_{LAYOUT}_s{W2.SEED}{W2.TAG}'; SF.OP['mark'] = 'half'; SF.OP['joins'] = [0]
    torch.manual_seed(W2.SEED); rng = np.random.default_rng(W2.SEED + 100); net = W2.Vol(W2.SEED)
    with torch.no_grad():
        a, b, c = layout(LAYOUT); net.r_raw.copy_(a); net.th.copy_(b); net.z_raw.copy_(c)
    start = dict(r=torch.sigmoid(net.r_raw).tolist(), th=net.th.tolist(), z=torch.sigmoid(net.z_raw).tolist())
    opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, W2.STEPS + 1):
        x, y, _ = SF.batch(rng, W2.BATCH, 8, [0], 'not'); S = int(rng.integers(16, 25)); l1, l2 = MA.run(net, x, 8, [S, S + 8], noise=W2.NOISE)
        loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 500 == 0 or step == 1:
            acc = float(((l1 > 0).float() == y).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{NAME} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    with torch.no_grad():
        ev = {}
        for n in (8, 16, 32, 64, 128):
            SF.OP['joins'] = [0]; x, y, _ = SF.batch(np.random.default_rng(999 + n), 200, n, [0], 'not'); p = (MA.run(net, x, n, [3 * n])[0] > 0).float(); ev[n] = float((p == y).all(1).float().mean())
        print(f'{NAME} one seam at join 0, exact at 8/16/32/64/128 bits: ' + ' '.join(f'{v:.3f}' for v in ev.values()), flush=True)
    kt = SF.kit(net, 'half', 'not', NAME)
    json.dump(dict(name=NAME, layout=LAYOUT, seed=W2.SEED, steps=W2.STEPS, start=start, hist=hist, test=ev, kit=kt, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
