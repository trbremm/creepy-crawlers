"""Length generalisation of binary addition with a shared-rule volume.
Digits (least significant first) sit along a row of W positions; above each position is a column of D neurons.
Each neuron links to its 3 neighbours along the row in its own layer and the layers just above and below (3x3 band).
The two numbers enter the bottom two layers; the volume settles T times (leaky tanh, same weights each settle);
each position's sum bit is read from its column.
Usage: python add.py KIND TMODE SEED     KIND tied|untied   TMODE fixed|scaled|random"""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
TRAIN_BITS = 8
NOISE = float(os.environ.get('NOISE', '0'))
SYM = os.environ.get('SYM', '0') == '1'   # LOG 2026-12-05 16:00 (folding funnel): symmetric connections, K[d,e,k] = K[e,d,2-k] (A acts on B as B on A), so the settling has an energy it can only run down


class Vol1D(nn.Module):
    def __init__(self, kind, W, D=12):
        super().__init__(); self.kind, self.D = kind, D
        band = ((torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1).float()
        self.register_buffer('band', band[:, :, None])
        if kind == 'tied':
            self.K = nn.Parameter(torch.randn(D, D, 3) * 0.3)
            self.b = nn.Parameter(torch.zeros(D, 1)); self.wo = nn.Parameter(torch.randn(D) * 0.3)
        else:
            self.K = nn.Parameter(torch.randn(W, D, D, 3) * 0.3)
            self.b = nn.Parameter(torch.zeros(W, D)); self.wo = nn.Parameter(torch.randn(W, D) * 0.3)
        self.win = nn.Parameter(torch.randn(2, 2) * 1.0)  # inputs a, b -> layers 0, 1
        self.gated = os.environ.get('GATE', '0') == '1'
        if self.gated:  # each neuron decides, from its neighbours, how much to update this settle
            self.Kg = nn.Parameter(torch.randn(D, D, 3) * 0.3); self.bg = nn.Parameter(torch.full((D, 1), -1.0))
        self.leak = nn.Parameter(torch.zeros(D, 1)); self.bo = nn.Parameter(torch.zeros(1))

    def forward(self, a, b, T):  # a, b: (B, W) in {0,1}
        B, W = a.shape
        u = torch.stack([2 * a - 1, 2 * b - 1], 1)  # (B,2,W)
        inp = torch.einsum('ij,bjw->biw', self.win, u)
        x = a.new_zeros(B, self.D, W); g = torch.sigmoid(self.leak)
        for _ in range(T):
            if self.kind == 'tied':
                K = 0.5 * (self.K + self.K.transpose(0, 1).flip(2)) if SYM else self.K
                pre = Fn.conv1d(Fn.pad(x, (1, 1)), K * self.band) + self.b
            else:
                xp = Fn.pad(x, (1, 1)).unfold(2, 3, 1)  # (B,D,W,3)
                pre = torch.einsum('bewk,wdek->bdw', xp, self.K * self.band[None]) + self.b.T[None]
            pre = pre.clone(); pre[:, :2] += inp
            if self.training and NOISE > 0: x = x + NOISE * torch.randn_like(x)
            if self.gated:
                Kg = 0.5 * (self.Kg + self.Kg.transpose(0, 1).flip(2)) if SYM else self.Kg
                gg = torch.sigmoid(Fn.conv1d(Fn.pad(x, (1, 1)), Kg * self.band) + self.bg)
                x = (1 - gg) * x + gg * torch.tanh(pre)
            else:
                x = (1 - g) * x + g * torch.tanh(pre)
        if self.kind == 'tied': return torch.einsum('bdw,d->bw', x, self.wo) + self.bo
        return torch.einsum('bdw,wd->bw', x, self.wo) + self.bo


def batch(rng, n, bits, W):
    """Numbers of random length 1..bits, padded to width W. Returns a, b, sum bits (n, W)."""
    L = rng.integers(1, bits + 1, n)
    a = (rng.random((n, W)) < 0.5) & (np.arange(W)[None] < L[:, None])
    b = (rng.random((n, W)) < 0.5) & (np.arange(W)[None] < L[:, None])
    if os.environ.get('HARD', '0') == '1':  # a quarter of the batch: long carry chains
        k = n // 4; Lk = L[:k]
        pa = rng.random((k, W)) < 0.5; pb = ~pa
        msk = np.arange(W)[None] < Lk[:, None]; pa &= msk; pb &= msk
        g = rng.random(k) < 0.5; pa[:, 0] = g; pb[:, 0] = g
        a[:k], b[:k] = pa, pb
    return a.astype(np.float32), b.astype(np.float32), add_bits(a, b)


def add_bits(a, b):
    a, b = np.asarray(a, np.int64), np.asarray(b, np.int64)
    s = np.zeros(a.shape, np.float32); c = np.zeros(len(a), np.int64)
    for i in range(a.shape[1]):
        t = a[:, i] + b[:, i] + c; s[:, i] = t % 2; c = t // 2
    return s


def T_for(mode, W, rng=None):
    if mode == 'fixed': return 2 * (TRAIN_BITS + 1)
    if mode == 'scaled': return 2 * W
    if mode == 'long': return int(rng.integers(W, 8 * W + 1))
    return int(rng.integers(W, 3 * W + 1))  # random


def train(kind, mode, seed, steps=3000):
    rng = np.random.default_rng(seed); torch.manual_seed(seed); W = TRAIN_BITS + 1
    m = Vol1D(kind, W); opt = torch.optim.Adam(m.parameters(), 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        bits = TRAIN_BITS
        if os.environ.get('CURR', '0') == '1': bits = int(min(TRAIN_BITS, 2 + (TRAIN_BITS - 1) * it / (0.6 * steps)))
        a, b, s = (torch.tensor(v) for v in batch(rng, 128, bits, W))
        if mode == 'two':  # the answer must be right after T1 settles and still right much later
            T1 = int(rng.integers(W, 3 * W + 1)); T2 = T1 + int(rng.integers(W, 6 * W + 1))
            loss = 0.5 * (Fn.binary_cross_entropy_with_logits(m(a, b, T1), s) + Fn.binary_cross_entropy_with_logits(m(a, b, T2), s))
        else:
            loss = Fn.binary_cross_entropy_with_logits(m(a, b, T_for(mode, W, rng)), s)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step()
    return m


@torch.no_grad()
def test(m, n, T, seed=0):
    rng = np.random.default_rng(seed); W = n + 1
    a = (rng.random((256, W)) < 0.5) & (np.arange(W)[None] < n); b = (rng.random((256, W)) < 0.5) & (np.arange(W)[None] < n)
    # worst cases: a carry that ripples through every bit
    # long carry chains: positions 1..n-1 only pass a carry on (a xor b = 1); position 0 either creates one or not.
    # The two versions differ in every output bit, so they cannot both be guessed from nearby digits.
    pa = rng.random((64, W)) < 0.5; pa[:, n:] = 0; pb = ~pa; pb[:, n:] = 0
    ca, cb = pa.copy(), pb.copy(); ca[:, 0] = 1; cb[:, 0] = 1      # carry created at the bottom
    na, nb = pa.copy(), pb.copy(); na[:, 0] = 0; nb[:, 0] = 0      # no carry
    wa = np.concatenate([ca, na]); wb = np.concatenate([cb, nb])
    out = {}
    for name, A, B in [('random', a, b), ('chain', wa, wb)]:
        S = add_bits(A, B); P = (m(torch.tensor(A, dtype=torch.float32), torch.tensor(B, dtype=torch.float32), T) > 0).numpy()
        out[name] = float((P == S).all(1).mean())
        if name == 'random': out['bit'] = float((P == S).mean())
    return out


if __name__ == '__main__':
    kind, mode, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    t0 = time.time(); m = train(kind, mode, seed, steps=int(os.environ.get('STEPS', '3000'))); m.eval()
    res = dict(sym=int(SYM), tag=os.environ.get('TAG', ''), kind=kind, mode=mode, seed=seed, hard=os.environ.get('HARD', '0'), gate=os.environ.get('GATE', '0'), noise=NOISE, curr=os.environ.get('CURR', '0'), steps=int(os.environ.get('STEPS', '3000')), secs=None)
    if kind == 'untied':
        res['n8'] = test(m, 8, 2 * 9)
    else:
        for n in [8, 16, 32, 64, 128]:
            W = n + 1
            res[f'n{n}'] = {'T=fixed18': test(m, n, 18), 'T=2W': test(m, n, 2 * W), 'T=4W': test(m, n, 4 * W), 'T=8W': test(m, n, 8 * W)}
    res['secs'] = round(time.time() - t0)
    os.makedirs('runs', exist_ok=True); torch.save(m.state_dict(), f"runs/{kind}_{mode}_{seed}{os.environ.get('TAG', '')}.pt")
    print(json.dumps(res), flush=True)
