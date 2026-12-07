"""Is a twisted seam a design element? Train loops on the INVERTED end-around carry (owner, 2026-12-07: could a Moebius twist "be an operation").
  SEAM=<none|seam_half|seam_mirror|open> TASK=<inv|wrap> SEED=1 python twistadd.py  -> results/twistadd_<task>_<seam>_s<seed>.json
Task `inv`: binary addition where the OPPOSITE of the carry out of the top bit enters at the bottom bit (the arithmetic of 2^n + 1; `wrap` is the
plain end-around carry of modadd.py, 2^n - 1). In a plain loop every slice has the same surroundings, so no place can know it is the one where
the carry must be turned over. A seam (one place where the next slice is seen turned by half a turn, or mirrored) is such a place, made by
geometry alone. `open`: the open cylinder (control). Volume, training and test as modadd.py (wave2.Vol, D = 1, axis term on, train 8 bits,
test 8-128), except for the geometry (twist.bands) and the targets."""
import os, sys, json, time
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); SEAM, TASK = os.environ.get('SEAM', 'none'), os.environ.get('TASK', 'inv')
os.environ['GEO'] = 'cyl_open' if SEAM == 'open' else 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA, twist as TW
if SEAM == 'open': W2.Vol.bands = TW.ORIG
else: TW.OP['kind'] = SEAM
NAME = f'twistadd_{TASK}_{SEAM}_s{W2.SEED}{W2.TAG}'; KEY = 'wrap_inv' if TASK == 'inv' else 'wrap'


def batch(rng, B, n):
    a = rng.integers(0, 2, (B, n)); b = rng.integers(0, 2, (B, n)); t = TW.targets(a, b)
    return torch.tensor(np.stack([a, b], -1)), torch.tensor(t[KEY], dtype=torch.float32), t


@torch.no_grad()
def evaluate(net, rng, B=200):
    res = {}
    for n in (8, 16, 32, 64, 128):
        x, y, t = batch(rng, B, n); l1, l2 = MA.run(net, x, n, [3 * n, 3 * n + 20]); p = (l1 > 0).numpy().astype(int)
        res[n] = dict(exact=float((p == t[KEY]).all(1).mean()), bit=float((p == t[KEY]).mean()), stable=float(((l1 > 0) == (l2 > 0)).all(1).float().mean()), **{'as_' + k: float((p == v).all(1).mean()) for k, v in t.items()})
    return res


if __name__ == '__main__':
    torch.manual_seed(W2.SEED); rng = np.random.default_rng(W2.SEED + 100); net = W2.Vol(W2.SEED); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, W2.STEPS + 1):
        x, y, _ = batch(rng, W2.BATCH, 8); S = int(rng.integers(16, 25)); l1, l2 = MA.run(net, x, 8, [S, S + 8], noise=W2.NOISE)
        loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 500 == 0 or step == 1:
            acc = float(((l1 > 0).float() == y).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{NAME} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    for n, r in ev.items(): print(f'{NAME} test {n}: exact {r["exact"]:.3f} bit {r["bit"]:.3f} stable {r["stable"]:.2f} | as wrap {r["as_wrap"]:.2f} inv {r["as_wrap_inv"]:.2f} carry0 {r["as_carry0"]:.2f} carry1 {r["as_carry1"]:.2f}', flush=True)
    json.dump(dict(name=NAME, seam=SEAM, task=TASK, seed=W2.SEED, steps=W2.STEPS, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
