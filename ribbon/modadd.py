"""Modular addition on the looping ribbon (owner, 2026-12-06 23:42: "I guess the torus could be for modular additions").

Addition with END-AROUND CARRY: the carry out of the top bit is added back into the bottom bit (one's-complement addition,
i.e. a + b modulo 2^n - 1). One bit pair per slice, n bits on n slices, no padding. On a loop the top slice's neighbour IS the
bottom slice, so the wrap-round carry is a local step. On the open cylinder the carry has to travel back through all n slices.
(When every bit pair is 0+1 / 1+0 there is no carry anywhere and the target takes carry 0; this happens for 1 in 2^n pairs.)

Volume: wave2.Vol (no links; what j sends to i is a sum of distance bands times shared D x D matrices; D=1 by default).
GEO = cyl_loop | cyl_open | torus (see wave2.py). Train 8 bits, test 8, 16, 32, 64, 128; settle 3 steps per slice, scored at S and
S+8 in training; test also at S+20.
  GEO=cyl_loop AXIS=1 SEED=1 python modadd.py   -> results/modadd_cyl_loop_D1_A1_s1.json
"""
import os, sys, json, time, math
os.environ.setdefault('D', '1')
import numpy as np, torch, warnings
warnings.filterwarnings('ignore'); torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2
K, D = W2.K, W2.D
NAME = f'modadd_{W2.GEO}_D{D}_A{W2.AXIS}_s{W2.SEED}{W2.TAG}'
STEPS, BITS = W2.STEPS, 8

def batch(rng, B, n):
    a = rng.integers(0, 2, (B, n)); b = rng.integers(0, 2, (B, n)); s = np.zeros((B, n), int)
    for i in range(B):
        c = 0
        for _ in range(2):          # second pass adds the end-around carry
            cc = c; out = []
            for t in range(n):
                v = a[i, t] + b[i, t] + cc; out.append(v % 2); cc = v // 2
            if _ == 0: c = cc
        s[i] = out
    return torch.tensor(np.stack([a, b], -1)), torch.tensor(s, dtype=torch.float32)

def check():
    rng = np.random.default_rng(0); x, y = batch(rng, 500, 8); w = 2 ** np.arange(8)
    A = (x[..., 0].numpy() * w).sum(1); B = (x[..., 1].numpy() * w).sum(1); S = (y.numpy() * w).sum(1)
    ok = ((A + B) % 255 == S % 255).mean(); print('end-around carry check (mod 255):', ok); assert ok == 1

def run(net, bits, T, steps, noise=0.0):
    Bn = len(bits); I, J, bd, ax, N = net.bands(T); dense = T <= 24
    mats = [(bd[:, k], net.B[k]) for k in range(4)] + ([(bd[:, k] * ax, net.G[k]) for k in range(4)] if W2.AXIS else [])
    if dense: Ws = [(torch.zeros(N, N).index_put((I, J), w), M) for w, M in mats]
    else: Ws = [(torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce(), M) for w, M in mats]
    x = (2 * bits - 1).float()                                                   # (B,T,2)
    drive = (x[:, :, None, None, :] * net.gin[None, None]).sum(-1).reshape(Bn, N, D) + net.bias.repeat(T, 1)
    h = torch.zeros(Bn, N, D); outs = {}
    for st in range(1, max(steps) + 1):
        heard = 0
        for W, M in Ws:
            hm = h @ M.T
            heard = heard + (torch.einsum('ij,bjd->bid', W, hm) if dense else torch.sparse.mm(W, hm.permute(1, 0, 2).reshape(N, Bn * D)).reshape(N, Bn, D).permute(1, 0, 2))
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(h @ net.A.T + heard + drive)
        if noise: h = h + noise * torch.randn_like(h)
        if st in steps: outs[st] = (h.reshape(Bn, T, K, D) * net.ro).sum((-1, -2)) + net.c
    return [outs[st] for st in steps]

@torch.no_grad()
def evaluate(net, rng, B=200):
    res = {}
    for n in (8, 16, 32, 64, 128):
        S = 3 * n; x, y = batch(rng, B, n); l1, l2 = run(net, x, n, [S, S + 20]); r = {}
        for nm, l in (('S', l1), ('S+20', l2)):
            p = (l > 0).float(); r[nm] = dict(bit=float((p == y).float().mean()), exact=float((p == y).all(1).float().mean()))
        # numbers whose sum needs the wrap-round carry
        wrap = torch.tensor([int(((xx[:, 0] + xx[:, 1]) * (2 ** torch.arange(n))).sum() >= 2 ** n) if n <= 60 else -1 for xx in x])
        p = (l1 > 0).float(); ok = (p == y).all(1).float()
        if n <= 60: r['exact_wrap'] = float(ok[wrap == 1].mean()); r['exact_nowrap'] = float(ok[wrap == 0].mean())
        r['stable'] = float(((l1 > 0) == (l2 > 0)).all(1).float().mean()); res[n] = r
    return res

if __name__ == '__main__':
    if os.environ.get('CHECK'): check(); sys.exit()
    torch.manual_seed(W2.SEED); rng = np.random.default_rng(W2.SEED + 100)
    net = W2.Vol(W2.SEED); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x, y = batch(rng, W2.BATCH, BITS); S = int(rng.integers(2 * BITS, 3 * BITS + 1))
        l1, l2 = run(net, x, BITS, [S, S + 8], noise=W2.NOISE)
        loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            acc = float(((l1 > 0).float() == y).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc))
            print(f'{NAME} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    for n, r in ev.items(): print(f'{NAME} test {n}: exact {r["S"]["exact"]:.3f} bit {r["S"]["bit"]:.3f} | +20 {r["S+20"]["exact"]:.3f} | stable {r["stable"]:.2f}' + (f' | wrap {r["exact_wrap"]:.2f} nowrap {r["exact_nowrap"]:.2f}' if 'exact_wrap' in r else ''), flush=True)
    json.dump(dict(name=NAME, geo=W2.GEO, D=D, axis=W2.AXIS, seed=W2.SEED, steps=STEPS, hist=hist, test=ev,
                   state={k: v.tolist() for k, v in net.state_dict().items()}, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
