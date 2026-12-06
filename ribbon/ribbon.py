"""Looping point-cloud ribbon: does a volume with no ends extrapolate addition to longer numbers? (owner, 2026-12-06:
"lays neurons along a cylinder that loops at the end of the axis, kinda like an infinite ribbon"; "But with volume";
"They are not wired, their weights are from distance to nearest neighbors").

How a neuron's links are decided (standing rule): THERE ARE NO LEARNED LINKS. Each neuron is a point in a solid cylinder and holds
one number. The strength from neuron j to neuron i is a function of their separation only:
    W_ij = window(d) * [ f(d) + AXIS * g(d) * dz / d ]      d = distance, dz = separation along the cylinder's axis
f and g are two curves shared by the whole volume (4 bands each, the band heights are learned: 8 numbers in all). window cuts
everything beyond REACH (1.6 slices). With AXIS=0 the strength depends on distance only (symmetric: i hears j as j hears i). With
AXIS=1 it may also depend on which way along the axis the neighbour lies (the owner's 'projection on the volume axis' idea, 21:16).
Training MOVES THE POINTS; the strengths follow from where the points end up.

The volume is cut into slices along the axis, one per bit. Every slice holds the same K points (their positions inside a slice are
learned, so all slices are copies: that is what lets the volume be lengthened). Per point (shared by its copies): a bias, how much
it takes in of the slice's two input bits, how much it adds to the slice's answer. LOOP=1: the axis closes on itself (distance
along the axis is measured round the loop: no ends). LOOP=0: the same cloud with two open ends (control).

Task: add two numbers, one bit pair per slice (lowest bit in slice 0, axis runs from low to high bits). Train 8 bits (10 slices:
two zero slices on top so the last carry has room and never wraps round the loop). Test 8..128 bits on a volume made of n+2
slices of the same points. Each neuron: h <- (1-a) h + a tanh(sum_j W_ij h_j + bias + gains . bits) (+ noise while training).
Settle S steps; scored at two settle counts (lesson: settling must reach a resting point).

  LOOP=1 AXIS=1 SEED=1 python ribbon.py      -> results/ribbon_L1_A1_s1.json, runs/ribbon_L1_A1_s1.pt
"""
import os, sys, json, time, math
import numpy as np, torch, warnings
warnings.filterwarnings('ignore')
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda k, d: type(d)(os.environ.get(k, d))
LOOP, AXIS, SEED = E('LOOP', 1), E('AXIS', 1), E('SEED', 1)
K, R, REACH, ALPHA, NOISE = E('K', 16), 1.0, E('REACH', 1.6), 0.5, E('NOISE', 0.05)
STEPS, BATCH, LR, BITS = E('STEPS', 4000), 64, E('LR', 0.01), 8
TAG = os.environ.get('TAG', '')
CENTRES = torch.tensor([0.0, 0.4, 0.8, 1.2]); BW = 0.3
NAME = f'ribbon_L{LOOP}_A{AXIS}_s{SEED}{TAG}'

class Ribbon(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed)
        u = torch.rand(K, 3, generator=g)
        # place points uniformly in the solid slice: r = R*sqrt(u0), angle 2*pi*u1, z = u2. Stored unconstrained.
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95)
        self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1])
        z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        self.fa = torch.nn.Parameter(0.3 * torch.randn(4, generator=g))           # distance curve band heights
        self.ga = torch.nn.Parameter(0.3 * torch.randn(4, generator=g) * AXIS)   # axis curve band heights
        self.bias = torch.nn.Parameter(0.1 * torch.randn(K, generator=g))
        self.gin = torch.nn.Parameter(0.5 * torch.randn(K, 2, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, generator=g)); self.c = torch.nn.Parameter(torch.zeros(1))

    def points(self, T):
        """positions of all T*K points (slice-major)"""
        r = R * torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw)
        x, y = r * torch.cos(self.th), r * torch.sin(self.th)
        t = torch.arange(T, dtype=torch.float32)[:, None]
        return torch.stack([x.expand(T, K), y.expand(T, K), t + z], -1).reshape(T * K, 3)

    def weights(self, T, loop, sparse=False):
        p = self.points(T); N = len(p)
        if sparse:  # only pairs within reach along the axis (slices i-2..i+2), for long test volumes
            si = torch.arange(N) // K; off = torch.arange(-2, 3)
            sj = (si[:, None] + off[None]); keep = (sj >= 0) & (sj < T) if not loop else torch.ones_like(sj, dtype=torch.bool)
            sj = sj % T
            I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K)
            m = keep[:, :, None].expand(N, 5, K); I, J = I[m], J[m]; uniq = I * N + J; uniq, idx = torch.unique(uniq, return_inverse=False, return_counts=False), None
            I, J = uniq // N, uniq % N
        else:
            I, J = torch.meshgrid(torch.arange(N), torch.arange(N), indexing='ij'); I, J = I.flatten(), J.flatten()
        m = I != J; I, J = I[m], J[m]
        dv = p[J] - p[I]; dz = dv[:, 2]
        if loop: dz = dz - T * torch.round(dz / T)
        d = torch.sqrt(dv[:, 0] ** 2 + dv[:, 1] ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2
        bands = torch.exp(-((d[:, None] - CENTRES) / BW) ** 2)
        w = win * (bands @ self.fa + AXIS * (bands @ self.ga) * dz / d)
        if sparse:
            return torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce()
        W = torch.zeros(N, N); W[I, J] = w; return W

    def run(self, bits, loop, steps, noise=0.0, record=None):
        """bits: (B, T, 2) in {0,1}. Returns logits (B, T) after each count in steps (a list)."""
        B, T, _ = bits.shape; sparse = T > 24
        W = self.weights(T, loop, sparse)
        x = (2 * bits - 1).float()
        drive = (x[:, :, None, :] * self.gin).sum(-1).reshape(B, T * K) + self.bias.repeat(T)
        h = torch.zeros(B, T * K); out = {}
        for s in range(1, max(steps) + 1):
            hw = torch.sparse.mm(W, h.T).T if sparse else h @ W.T
            h = (1 - ALPHA) * h + ALPHA * torch.tanh(hw + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if record is not None: record.append(h[0].detach().clone())
            if s in steps: out[s] = (h.reshape(B, T, K) * self.ro).sum(-1) + self.c
        return [out[s] for s in steps]

def batch(rng, B, n, T, start=0):
    a = rng.integers(0, 2, (B, n)); b = rng.integers(0, 2, (B, n))
    A = np.zeros((B, T), int); Bb = np.zeros((B, T), int); A[:, start:start + n] = a; Bb[:, start:start + n] = b
    s = np.zeros((B, T), int); c = np.zeros(B, int)
    for t in range(T):
        v = A[:, t] + Bb[:, t] + c; s[:, t] = v % 2; c = v // 2
    assert (c == 0).all()
    return torch.tensor(np.stack([A, Bb], -1)), torch.tensor(s, dtype=torch.float32)

def settle_for(T): return 3 * T

@torch.no_grad()
def evaluate(net, rng, ns=(8, 16, 32, 64, 128), B=200):
    res = {}
    for n in ns:
        T = n + 2; S = settle_for(T); x, y = batch(rng, B, n, T)
        l1, l2 = net.run(x, LOOP, [S, S + 20])
        r = {}
        for nm, l in (('S', l1), ('S+20', l2)):
            p = (l > 0).float(); r[nm] = dict(bit=float((p == y).float().mean()), exact=float((p == y).all(1).float().mean()))
        r['stable'] = float(((l1 > 0) == (l2 > 0)).all(1).float().mean())
        res[n] = r
    # the number placed away from the axis's start: 32 bits on 48 slices, lowest bit in slice 8 (open control: away from its end)
    T = 48; S = settle_for(T); x, y = batch(rng, B, 32, T, start=8); l1, = net.run(x, LOOP, [S]); p = (l1 > 0).float()
    res['shift32'] = dict(S=dict(bit=float((p == y).float().mean()), exact=float((p == y).all(1).float().mean())))
    return res

if __name__ == '__main__':
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100)
    net = Ribbon(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR)
    T = BITS + 2; hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x, y = batch(rng, BATCH, BITS, T); S = int(rng.integers(2 * T, 3 * T + 1))
        l1, l2 = net.run(x, LOOP, [S, S + 8], noise=NOISE)
        loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            with torch.no_grad():
                acc = float(((l1 > 0).float() == y).all(1).float().mean())
            hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{NAME} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time()-t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    for n, r in ev.items(): print(f'{NAME} test {n}: exact {r["S"]["exact"]:.3f} bit {r["S"]["bit"]:.3f}' + (f' | +20 steps exact {r["S+20"]["exact"]:.3f} | stable {r["stable"]:.2f}' if 'stable' in r else ''), flush=True)
    with torch.no_grad():
        geo = dict(r=(R * torch.sigmoid(net.r_raw)).tolist(), theta=net.th.tolist(), z=torch.sigmoid(net.z_raw).tolist(),
                   fa=net.fa.tolist(), ga=net.ga.tolist(), bias=net.bias.tolist(), gin=net.gin.tolist(), ro=net.ro.tolist())
    os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/runs', exist_ok=True)
    json.dump(dict(name=NAME, loop=LOOP, axis=AXIS, seed=SEED, K=K, steps=STEPS, reach=REACH, noise=NOISE, lr=LR, hist=hist, test=ev,
                   geometry=geo, params=sum(p.numel() for p in net.parameters()), minutes=(time.time() - t0) / 60),
              open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
