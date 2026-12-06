"""Extrapolation as looping: does a learned local step, repeated, carry far beyond training?

Owner (2026-12-06): "extrapolation is something that can loop indefinitely towards its ends".
Read here as: a shared local rule that is applied again and again (looped in depth/time, and tiled
along space) should carry to any length or magnitude, as long as the extra size can be met with
extra repetitions of the same step.

One 1-D volume family (as arith/add.py): a row of W positions, a column of D neurons above each,
3-wide links along the row, links only to the layers just above and below; gated leaky-tanh
settling with neuron noise in training (the recipe that made long addition work, LOG/CLAUDE.md).

MODEL
  plain   shared along the row, but a separate rule for every settle (a stack of L layers).
          It cannot run longer than L at test. ('cyc' evaluation repeats the stack, untrained.)
  tied    one rule, looped T times; trained at two settle counts (right early, still right later).
  coarse  tied + a pyramid: half-size copies of the row (pool by 2, as many levels as the row needs),
          the same rule at every level (tied across scale), each level linked to the next finer and
          coarser one. A level-s link spans 2^s cells: rescaled input, hubs and long links in one.

TASK
  add     binary addition, numbers 1..8 bits in training; tested on 8..256 bits (length).
  mvplace a dot moves by v cells; v is given as a gauge bar of |v| cells behind the dot (place code).
  mvrate  the same, but v is given as a number at the dot (amplitude v/4) (rate code).
          Training |v| <= 4; tested up to |v| = 24 (magnitude).

Usage: python loopx.py MODEL TASK SEED     env STEPS (default 3000), THREADS (1), TAG
Writes results/loopx_<task>_<model>_<seed><tag>.json and runs/loopx_<...>.pt
"""
import sys, os, json, time, math
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
HERE = os.path.dirname(os.path.abspath(__file__))
NOISE = 0.1
D = 12
VTR = 4            # largest |v| in training (move tasks)
WTR_MOVE = 16      # row width in training (move tasks)
ADD_BITS = 8


def pool2(x):  # (B,D,W) -> (B,D,ceil(W/2))
    if x.shape[2] % 2: x = Fn.pad(x, (0, 1))
    return 0.5 * (x[:, :, 0::2] + x[:, :, 1::2])


def up2(x, W):  # (B,D,w) -> (B,D,W)
    return x.repeat_interleave(2, dim=2)[:, :, :W]


def levels_for(W):
    return max(1, math.ceil(math.log2(max(W, 2))))


class Vol(nn.Module):
    def __init__(self, model, L=0):
        super().__init__(); self.model = model
        band = ((torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1).float()
        self.register_buffer('band', band[:, :, None])
        n = L if model == 'plain' else 1
        self.L = n
        self.K = nn.Parameter(torch.randn(n, D, D, 3) * 0.3)
        self.Kg = nn.Parameter(torch.randn(n, D, D, 3) * 0.3)
        self.b = nn.Parameter(torch.zeros(n, D, 1)); self.bg = nn.Parameter(torch.full((n, D, 1), -1.0))
        if model == 'coarse':  # links between neighbouring levels (pointwise D x D), shared by all levels
            self.Uc = nn.Parameter(torch.randn(D, D) * 0.1)   # from the coarser level (upsampled)
            self.Fc = nn.Parameter(torch.randn(D, D) * 0.1)   # from the finer level (pooled)
        self.win = nn.Parameter(torch.randn(2, 2)); self.bin = nn.Parameter(torch.zeros(2, 1))
        self.wo = nn.Parameter(torch.randn(D) * 0.3); self.bo = nn.Parameter(torch.zeros(1))
        self.gain = 1.0    # eigen dial probe: scales the recurrent kernel at test time

    def step(self, x, l, inp, extra=None):
        K = self.K[l] * self.band * self.gain
        pre = Fn.conv1d(Fn.pad(x, (1, 1)), K) + self.b[l]
        if extra is not None: pre = pre + extra
        if inp is not None: pre = torch.cat([pre[:, :2] + inp, pre[:, 2:]], 1)
        gg = torch.sigmoid(Fn.conv1d(Fn.pad(x, (1, 1)), self.Kg[l] * self.band) + self.bg[l])
        return (1 - gg) * x + gg * torch.tanh(pre)

    def forward(self, u, T, cyc=False):  # u: (B,2,W) inputs; returns logits (B,W)
        B, _, W = u.shape
        inp = torch.einsum('ij,bjw->biw', self.win, u) + self.bin
        if self.model == 'coarse':
            S = levels_for(W); Ws = [W]
            for _ in range(S - 1): Ws.append((Ws[-1] + 1) // 2)
            xs = [u.new_zeros(B, D, w) for w in Ws]
            for t in range(T):
                if self.training: xs = [x + NOISE * torch.randn_like(x) for x in xs]
                new = []
                for s in range(S):
                    ex = 0
                    if s + 1 < S: ex = ex + torch.einsum('de,bew->bdw', self.Uc, up2(xs[s + 1], Ws[s]))
                    if s > 0: ex = ex + torch.einsum('de,bew->bdw', self.Fc, pool2(xs[s - 1]))
                    new.append(self.step(xs[s], 0, inp if s == 0 else None, ex))
                xs = new
            x = xs[0]
        else:
            x = u.new_zeros(B, D, W)
            for t in range(T):
                if self.training: x = x + NOISE * torch.randn_like(x)
                l = 0 if self.model == 'tied' else (t % self.L if cyc else min(t, self.L - 1))
                x = self.step(x, l, inp)
        return torch.einsum('bdw,d->bw', x, self.wo) + self.bo


# ---------------------------------------------------------------- tasks
def add_bits(a, b):
    a, b = np.asarray(a, np.int64), np.asarray(b, np.int64)
    s = np.zeros(a.shape, np.float32); c = np.zeros(len(a), np.int64)
    for i in range(a.shape[1]):
        t = a[:, i] + b[:, i] + c; s[:, i] = t % 2; c = t // 2
    return s


def add_batch(rng, n, bits, W):
    L = rng.integers(1, bits + 1, n)
    m = np.arange(W)[None] < L[:, None]
    a = (rng.random((n, W)) < 0.5) & m; b = (rng.random((n, W)) < 0.5) & m
    k = n // 4  # a quarter: long carry chains (HARD=1 of add.py)
    pa = (rng.random((k, W)) < 0.5) & m[:k]; pb = (~pa) & m[:k]
    g = rng.random(k) < 0.5; pa[:, 0] = g; pb[:, 0] = g
    a[:k], b[:k] = pa, pb
    return a, b, add_bits(a, b)


def add_u(a, b):
    return torch.tensor(np.stack([2 * a - 1., 2 * b - 1.], 1), dtype=torch.float32)


def move_batch(rng, n, vmax, W, code, vmin=0):
    v = rng.integers(vmin, vmax + 1, n) * rng.choice([-1, 1], n)
    av = np.abs(v)
    lo = av; hi = W - 1 - av              # gauge behind and target ahead both on the row
    p = (lo + rng.random(n) * (hi - lo + 1)).astype(int)
    u = np.zeros((n, 2, W), np.float32); u[np.arange(n), 0, p] = 1
    for i in range(n):
        if code == 'place':
            for k in range(1, av[i] + 1): u[i, 1, p[i] - np.sign(v[i]) * k] = 1
        else:
            u[i, 1, p[i]] = v[i] / VTR
    return torch.tensor(u), torch.tensor(p + v), v


# ---------------------------------------------------------------- training
def train(model, task, seed, steps):
    rng = np.random.default_rng(seed); torch.manual_seed(seed)
    if task == 'add': W = ADD_BITS + 1
    else: W = WTR_MOVE
    L = 2 * W if task == 'add' else int(1.5 * W)   # plain: fixed depth = its training settle count
    m = Vol(model, L)
    opt = torch.optim.Adam(m.parameters(), 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    log = []
    for it in range(steps):
        if task == 'add':
            a, b, s = add_batch(rng, 128, ADD_BITS, W); u = add_u(a, b); s = torch.tensor(s)
            lf = lambda z: Fn.binary_cross_entropy_with_logits(z, s)
        else:
            u, tgt, _ = move_batch(rng, 128, VTR, W, task[2:])
            lf = lambda z: Fn.cross_entropy(z, tgt)
        if model == 'plain':
            loss = lf(m(u, L))
        else:  # right after T1 settles and still right much later (recipe)
            T1 = int(rng.integers(W, 2 * W + 1)); T2 = T1 + int(rng.integers(W, 2 * W + 1))
            loss = 0.5 * (lf(m(u, T1)) + lf(m(u, T2)))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step()
        if it % 100 == 0 or it == steps - 1:
            log.append((it, round(float(loss), 4)))
            print(it, round(float(loss), 4), flush=True)
    return m, L, log


# ---------------------------------------------------------------- tests
@torch.no_grad()
def test_add(m, n, T, cyc=False, seed=0):
    rng = np.random.default_rng(seed); W = n + 1
    msk = np.arange(W)[None] < n
    a = (rng.random((256, W)) < 0.5) & msk; b = (rng.random((256, W)) < 0.5) & msk
    pa = (rng.random((64, W)) < 0.5) & msk; pb = (~pa) & msk
    ca, cb = pa.copy(), pb.copy(); ca[:, 0] = 1; cb[:, 0] = 1
    na, nb = pa.copy(), pb.copy(); na[:, 0] = 0; nb[:, 0] = 0
    out = {}
    for name, A, B in [('random', a, b), ('chain', np.concatenate([ca, na]), np.concatenate([cb, nb]))]:
        S = add_bits(A, B); P = (m(add_u(A, B), T, cyc) > 0).numpy()
        out[name] = round(float((P == S).all(1).mean()), 4)
    return out


@torch.no_grad()
def test_move(m, code, v, T_of_W, cyc=False, seed=0):
    rng = np.random.default_rng(seed + v)
    W = 3 * v + 8; T = T_of_W(W, v)
    u, tgt, _ = move_batch(rng, 256, v, W, code, vmin=v)   # exactly |v| = v, both signs
    P = m(u, T, cyc).argmax(1)
    return round(float((P == tgt).float().mean()), 4)


def evaluate(m, model, task, L):
    m.eval(); res = {}
    if task == 'add':
        for n in [8, 16, 32, 64, 128, 256]:
            W = n + 1; r = {}
            if model == 'plain':
                r['T=L'] = test_add(m, n, L)
                r['cyc T=4W'] = test_add(m, n, 4 * W, cyc=True)
            else:
                for k in [1, 2, 4, 8, 16]:
                    if k == 16 and n > 64: continue
                    r[f'T={k}W'] = test_add(m, n, k * W)
            res[f'n{n}'] = r
        if model != 'plain':  # eigen dial probe: scale the recurrent kernel at test
            dial = {}
            for g in [0.8, 0.9, 1.1, 1.25]:
                m.gain = g; dial[str(g)] = {f'n{n}': test_add(m, n, 4 * (n + 1)) for n in [8, 64]}
            m.gain = 1.0; res['dial'] = dial
    else:
        code = task[2:]
        for v in [1, 2, 4, 6, 8, 12, 16, 24]:
            r = {}
            if model == 'plain':
                r['T=L'] = test_move(m, code, v, lambda W, v: L)
                r['cyc T=2W'] = test_move(m, code, v, lambda W, v: 2 * W, cyc=True)
            else:
                for k in [1, 2, 4, 8]:
                    r[f'T={k}W'] = test_move(m, code, v, lambda W, v, k=k: k * W)
            res[f'v{v}'] = r
        if model != 'plain':
            dial = {}
            for g in [0.8, 0.9, 1.1, 1.25]:
                m.gain = g; dial[str(g)] = {f'v{v}': test_move(m, code, v, lambda W, v: 2 * W) for v in [4, 12]}
            m.gain = 1.0; res['dial'] = dial
    return res


if __name__ == '__main__':
    model, task, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    steps = int(os.environ.get('STEPS', '3000')); tag = os.environ.get('TAG', '')
    t0 = time.time()
    m, L, log = train(model, task, seed, steps)
    out = dict(model=model, task=task, seed=seed, steps=steps, L=L, D=D, noise=NOISE,
               params=sum(p.numel() for p in m.parameters()), train_secs=round(time.time() - t0), log=log)
    out['test'] = evaluate(m, model, task, L)
    out['secs'] = round(time.time() - t0)
    os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/runs', exist_ok=True)
    name = f'loopx_{task}_{model}_{seed}{tag}'
    torch.save(m.state_dict(), f'{HERE}/runs/{name}.pt')
    json.dump(out, open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(json.dumps(out['test']), flush=True)
