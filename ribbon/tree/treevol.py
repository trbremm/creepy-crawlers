"""A volume shaped like the problem's tree, in curved (hyperbolic) and flat space (owner, 2026-12-07; REVIEW 11:55 option b).
TASK: parity tree. 2^depth bits sit on the leaves of a binary tree; every node must answer the parity (XOR) of the bits below it; the root answers
the parity of all of them. Train at depth 3 (8 bits), test at depths 3..7 (8 to 128 bits).
VOLUME (no wires, as wave2.py): every tree node carries the same motif of K points; their positions in the node's own frame are learned. Nodes
are placed by geom.frames: in the hyperbolic plane every node's surroundings are the same at every depth (screen: no crowding to depth 7 at
ALPHA 0.7); in the flat plane branches crowd in more and more as the tree grows. What point j sends to point i is a sum of 4 distance bands
(centres 0, .4, .8, 1.2, cut at 1.6) times learned weights; distance is measured in the node's plane (hyperbolic or flat). Per motif point:
bias, input gain (leaves only), answer weight. h <- (1 - a) h + a tanh(A h + W h + drive).
   GEO=<hyp|flat> ALPHA=0.7 SEED=1 python treevol.py   -> results/tree_<geo>_a<alpha>_s<seed>.json, runs/...pt"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import geom as G
torch.set_num_threads(1); torch.set_default_dtype(torch.float64)
E = lambda k, d: type(d)(os.environ.get(k, d))
GEO, ALPHA, ELL, SEED, K, STEPS = E('GEO', 'hyp'), E('ALPHA', 0.7), 1.0, E('SEED', 1), E('K', 8), E('STEPS', 4000); TASK = E('TASK', 'parity')
REACH, BW, A_UPD, NOISE, BATCH, LR = 1.6, 0.3, 0.5, 0.05, 64, 0.01; DTRAIN = int(os.environ.get('DTRAIN', '3'))
CEN = torch.tensor([0.0, 0.4, 0.8, 1.2]); NAME = f'tree_{GEO}_a{ALPHA}_s{SEED}' + ('' if TASK == 'parity' else f'_{TASK}') + ('' if K == 8 else f'_K{K}') + ('' if STEPS == 4000 else f'_st{STEPS}') + ('' if DTRAIN == 3 else f'_d{DTRAIN}')


class Tree:
    """fixed geometry of one depth: node frames as tensors, candidate point pairs"""
    def __init__(self, depth):
        F, dep = G.frames(depth, ALPHA, ELL, GEO); self.n = len(F); self.depth = depth; self.leaf = torch.tensor([d == depth for d in dep])
        if GEO == 'hyp': M = np.stack(F); self.M = torch.tensor(M)                                   # (n, 2, 2) complex
        else: self.p = torch.tensor(np.array([f[0] for f in F])); self.h = torch.tensor(np.array([f[1] for f in F]))
        c = G.place(F, GEO, np.array([0j]))[:, 0]; D = np.array([[G.dist(GEO, c[i], c[j]) for j in range(self.n)] for i in range(self.n)])
        a, b = np.nonzero(D < REACH + 1.4); self.na, self.nb = torch.tensor(a), torch.tensor(b)         # node pairs whose points can come within reach
        ka, kb = torch.meshgrid(torch.arange(K), torch.arange(K), indexing='ij'); ka, kb = ka.reshape(-1), kb.reshape(-1)
        I = (self.na[:, None] * K + ka[None]).reshape(-1); J = (self.nb[:, None] * K + kb[None]).reshape(-1); m = I != J
        self.I, self.J, self.kI, self.kJ = I[m], J[m], ka.repeat(len(a))[m], kb.repeat(len(a))[m]; self.N = self.n * K
        # parity targets need the leaves under each node
        self.under = [[l for l in range(self.n) if self.leaf[l] and self.is_below(l, i)] for i in range(self.n)]
        lv = [i for i in range(self.n) if self.leaf[i]]; self.leaves = lv
        self.U = torch.zeros(self.n, len(lv))
        for i in range(self.n):
            for l in self.under[i]: self.U[i, lv.index(l)] = 1.0

    @staticmethod
    def is_below(l, i):
        while l > i: l = (l - 1) // 2
        return l == i

    def positions(self, local):                     # local: (K,) complex -> (n*K,) complex
        if GEO == 'hyp':
            a, b, c, d = self.M[:, 0, 0, None], self.M[:, 0, 1, None], self.M[:, 1, 0, None], self.M[:, 1, 1, None]
            return ((a * local[None] + b) / (c * local[None] + d)).reshape(-1)
        return (self.p[:, None] + local[None] * torch.exp(1j * self.h[:, None])).reshape(-1)

    def dist(self, P):
        u, v = P[self.I], P[self.J]
        if GEO == 'hyp': return 2 * torch.atanh(torch.clamp((u - v).abs() / (1 - u.conj() * v).abs(), max=1 - 1e-12))
        return (u - v).abs()


class Vol(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed)
        self.rho = torch.nn.Parameter(torch.randn(K, generator=g) * 0.5); self.phi = torch.nn.Parameter(2 * math.pi * torch.rand(K, generator=g))
        self.B = torch.nn.Parameter(0.3 * torch.randn(4, generator=g)); self.A = torch.nn.Parameter(0.3 * torch.randn(1, generator=g))
        self.bias = torch.nn.Parameter(0.1 * torch.randn(K, generator=g)); self.gin = torch.nn.Parameter(0.5 * torch.randn(K, generator=g)); self.gfree = torch.nn.Parameter(0.1 * torch.randn(K, generator=g)); self.gop = torch.nn.Parameter(0.5 * torch.randn(K, generator=g))      # gop: the gate sign of an internal node (and/or task)
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, generator=g)); self.c = torch.nn.Parameter(torch.zeros(1))

    def local(self):
        r = 0.6 * torch.sigmoid(self.rho)                                    # within 0.6 of the node's centre (hyperbolic or flat distance)
        rad = torch.tanh(r / 2) if GEO == 'hyp' else r
        return rad * torch.exp(1j * self.phi)

    def run(self, tr, bits, steps, noise=0.0, ops=None):
        Bn = bits.shape[0]; P = tr.positions(self.local()); d = tr.dist(P); win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2
        w = (win[:, None] * torch.exp(-((d[:, None] - CEN) / BW) ** 2) * self.B).sum(1)
        Wm = torch.zeros(tr.N, tr.N).index_put((tr.I, tr.J), w, accumulate=True)
        x = torch.zeros(Bn, tr.n); x[:, tr.leaf] = 2 * bits - 1                                     # +-1 on leaves, 0 elsewhere
        leafm = tr.leaf.double()
        drive = x[:, :, None] * self.gin + (1 - leafm)[None, :, None] * self.gfree + self.bias
        if ops is not None: drive = drive + (ops * (1 - leafm))[:, :, None] * self.gop      # +1 = AND, -1 = OR, given to every internal node (its gate type, part of the circuit)
        drive = drive.reshape(Bn, tr.N)   # internal nodes know they are not leaves (a fixed local property)
        h = torch.zeros(Bn, tr.N); outs = {}
        for st in range(1, max(steps) + 1):
            h = (1 - A_UPD) * h + A_UPD * torch.tanh(self.A * h + h @ Wm.T + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if st in steps: outs[st] = (h.reshape(Bn, tr.n, K) * self.ro).sum(-1) + self.c
        return [outs[s] for s in steps]


def gates(tr, B, rng):
    """random gate per internal node (+1 AND, -1 OR); leaves 0"""
    o = torch.tensor(rng.choice([-1.0, 1.0], (B, tr.n))); o[:, tr.leaf] = 0.0; return o


def targets_andor(tr, bits, ops):
    v = torch.zeros(bits.shape[0], tr.n); v[:, tr.leaf] = bits
    for i in range(tr.n - 1, -1, -1):
        if tr.leaf[i]: continue
        a, b = v[:, 2 * i + 1], v[:, 2 * i + 2]; v[:, i] = torch.where(ops[:, i] > 0, a * b, torch.maximum(a, b))
    return v


def targets(tr, bits):
    c = bits @ tr.U.T
    return torch.remainder(c, 2) if TASK == 'parity' else (c > 0).double() if TASK == 'or' else (c >= tr.U.sum(1) / 2).double()      # parity | or | majority (ties count as 1)


@torch.no_grad()
def evaluate(net, rng, B=200):
    res = {}
    for depth in (3, 4, 5, 6, 7):
        tr = Tree(depth); bits = torch.tensor(rng.integers(0, 2, (B, 2 ** depth)), dtype=torch.float64); S = 6 * depth
        ops = gates(tr, B, rng) if TASK == 'andor' else None; y = targets_andor(tr, bits, ops) if ops is not None else targets(tr, bits)
        l1, l2 = net.run(tr, bits, [S, S + 20], ops=ops)
        flood = (bits @ tr.U.T > 0).double()      # flood = what a flood of activity would answer: 'something below is on'
        p = (l1 > 0).double(); dep = torch.tensor([int(math.floor(math.log2(i + 1))) for i in range(tr.n)])
        res[depth] = dict(root=float((p[:, 0] == y[:, 0]).double().mean()), all_nodes=float((p == y).all(1).double().mean()), node=float((p == y).double().mean()),
                          by_level=[float((p[:, dep == lv] == y[:, dep == lv]).double().mean()) for lv in range(depth + 1)], stable=float(((l1 > 0) == (l2 > 0)).all(1).double().mean()), flood_node=float((flood == y).double().mean()), flood_all=float((flood == y).all(1).double().mean()))
    return res


if __name__ == '__main__':
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100); net = Vol(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR); tr = Tree(DTRAIN); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        bits = torch.tensor(rng.integers(0, 2, (BATCH, 2 ** DTRAIN)), dtype=torch.float64); S = int(rng.integers(4 * DTRAIN, 6 * DTRAIN + 1))
        ops = gates(tr, BATCH, rng) if TASK == 'andor' else None; y = targets_andor(tr, bits, ops) if ops is not None else targets(tr, bits)
        l1, l2 = net.run(tr, bits, [S, S + 8], noise=NOISE, ops=ops); loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            acc = float(((l1 > 0).double() == y).all(1).double().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{NAME} step {step} loss {loss.item():.4f} all nodes {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    for dpt, r in ev.items(): print(f'{NAME} test depth {dpt} ({2 ** dpt} bits): root {r["root"]:.3f} all nodes {r["all_nodes"]:.3f} nodes {r["node"]:.3f} stable {r["stable"]:.2f} by level ' + ' '.join(f'{v:.2f}' for v in r['by_level']), flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/runs', exist_ok=True)
    json.dump(dict(name=NAME, geo=GEO, alpha=ALPHA, seed=SEED, steps=STEPS, K=K, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
