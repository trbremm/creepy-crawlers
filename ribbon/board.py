"""A standard port, toward designing a brain like a circuit board (owner, 2026-12-07: "the goal is to be able to design a brain like one would
design a circuit board"; LOG 14:17: parts joined end to end each work, but each writes the carry in its own private code).
PARTS are open chains of slices (one slice repeated, 16 points, one number per point, positions learned; as wave2.py with the axis term) that
do one job on a 1-bit chain signal c running from the low bit to the high bit:
  add - s = a xor b xor c, c' = majority(a, b, c)            (binary addition)
  sub - s = a xor b xor c, c' = 1 if a - b - c < 0            (binary subtraction, c is the borrow)
The PORT is two consecutive copies of one frozen slice: a slice of the trained wrap-around adder loop modadd_cyl_loop_D1_A1_s1 (places, gains,
bias, curves, all fixed), fed the fixed bits a = 1, b = 0. A frozen adder slice fed 1 and 0 passes the chain signal on unchanged, so the port is a
relay that writes the signal in ONE code, the reference's. It is two slices thick so that parts on either side are out of each other's reach
(slices 3 apart are >= 2 apart; reach 1.6): they can only talk through it. Port slices are not read out.
Links: what j sends to i = sum_k band_k(d) (B_k + G_k dz/d), with the LISTENER's curves (B, G) and self term, as hybrid.py.
Train a part:  FUNC=add|sub PORTS=1|0 SEED=1 python board.py  -> runs/board_<func>_<ported|bare>_s<seed>.pt, results/...json
  8 data slices; ported: 1 or 2 ports at random inner places per batch; bare: never a port. Carry in 0, carry out dropped. 4,000 steps, noise 0.05,
  scored at two settle counts (S in 20..28 and S + 8), as earlier runs.
Boards (no training):  BOARD=1 python board.py -> results/board_boards.json
  random boards of 4-bit segments, each segment a part drawn from the pool (at least two different parts), joined through ports or directly;
  designed answer: run the chain through every segment's own rule (ports pass c). Exact share of 200 sums at 16 and 32 bits."""
import os, sys, json, time, math, itertools
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_open'
import numpy as np, torch, torch.nn.functional as Fn
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2
K = W2.K; FUNC, PORTS, SEED = os.environ.get('FUNC', 'add'), int(os.environ.get('PORTS', '1')), W2.SEED; LABEL = int(os.environ.get('LABEL', '0')); PORTS = PORTS or LABEL; REF = 'modadd_cyl_loop_D1_A1_s1'; PW = 2


def params(net, detach=False):
    f = (lambda t: t.detach()) if detach else (lambda t: t)
    return dict(r=f(torch.sigmoid(net.r_raw)), th=f(net.th), z=f(torch.sigmoid(net.z_raw)), B=f(net.B.reshape(4)), G=f(net.G.reshape(4)), A=f(net.A.reshape(())),
                bias=f(net.bias[:, 0]), gin=f(net.gin[:, 0, :]), ro=f(net.ro[:, 0]), c=f(net.c.reshape(())))


def port():
    net = W2.Vol(1); net.load_state_dict(torch.load(f'{HERE}/runs/{REF}.pt', map_location='cpu')['state']); return params(net, True)


_pairs = {}
def pairs(T):
    if T not in _pairs:
        N = T * K; sl = torch.arange(N) // K; off = torch.arange(-2, 3); sj = sl[:, None] + off[None]; keep = (sj >= 0) & (sj < T)
        I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj.clamp(0, T - 1)[:, :, None] * K + torch.arange(K)).expand(N, 5, K); m = keep[:, :, None].expand(N, 5, K)
        u = torch.unique(I[m] * N + J[m]); I, J = u // N, u % N; m = I != J; _pairs[T] = (I[m], J[m])
    return _pairs[T]


def run(Ps, owner, xin, steps, noise=0.0):
    """Ps: list of part parameter dicts; owner[t]: which one owns slice t; xin [B, T, 2] in +-1. Returns per-slice read-outs at each step in `steps`."""
    T = len(owner); N = T * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K; o = torch.tensor(owner)[sl]
    st = lambda key: torch.stack([p[key] for p in Ps])
    r, th, z = st('r')[o, pt], st('th')[o, pt], st('z')[o, pt]; s = sl.float() + z; I, J = pairs(T)
    dz = s[J] - s[I]; dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    w = (bd * st('B')[o[I]]).sum(1) + (bd * st('G')[o[I]]).sum(1) * dz / d; W = torch.zeros(N, N).index_put((I, J), w)
    drive = (xin.repeat_interleave(K, 1) * st('gin')[o, pt]).sum(-1) + st('bias')[o, pt]; Aself = st('A')[o]; ro = st('ro')[o, pt]; c = st('c')[torch.tensor(owner)]
    h = torch.zeros_like(drive); out = {}
    for k in range(1, max(steps) + 1):
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(Aself * h + h @ W.T + drive)
        if noise: h = h + noise * torch.randn_like(h)
        if k in steps: out[k] = (h * ro).reshape(len(xin), T, K).sum(-1) + c
    return [out[k] for k in steps]


def layout(segs, ports):
    """segs: list of (part index, length); ports between segments if `ports`. Returns owner list, kind list ('d' data / 'p' port), data slice positions.
    Index 0 of the part list is always the port."""
    owner, kind = [], []
    for i, (p, n) in enumerate(segs):
        if i and ports: owner += [0] * PW; kind += ['p'] * PW
        owner += [p] * n; kind += ['d'] * n
    return owner, kind, [t for t, k in enumerate(kind) if k == 'd']


def design(a, b, funcs):
    """a, b [B, n] data bits; funcs[t] in add/sub per data bit. Chain starts at 0. Ports pass the signal on unchanged."""
    c = np.zeros(len(a), int); s = np.zeros_like(a)
    for t, f in enumerate(funcs):
        if f == 'add': v = a[:, t] + b[:, t] + c; s[:, t] = v % 2; c = v // 2
        else: v = a[:, t] - b[:, t] - c; s[:, t] = v % 2; c = (v < 0).astype(int)
    return s


def chain(a, b, funcs):
    """chain signal entering each data bit (and after the last): [B, n + 1]"""
    c = np.zeros(len(a), int); out = [c]
    for t, f in enumerate(funcs):
        v = a[:, t] + b[:, t] + c if f == 'add' else a[:, t] - b[:, t] - c; c = v // 2 if f == 'add' else (v < 0).astype(int); out.append(c)
    return np.stack(out, 1)


def inputs(a, b, kind):
    B = len(a); x = torch.zeros(B, len(kind), 2); di = [t for t, k in enumerate(kind) if k == 'd']
    x[:, di, 0] = torch.tensor(a * 2.0 - 1, dtype=torch.float32); x[:, di, 1] = torch.tensor(b * 2.0 - 1, dtype=torch.float32)
    pi = [t for t, k in enumerate(kind) if k == 'p']; x[:, pi, 0] = 1.0; x[:, pi, 1] = -1.0
    return x


@torch.no_grad()
def exact(Ps, segs, funcs, ports, n, rng, B=200):
    owner, kind, di = layout(segs, ports); a = rng.integers(0, 2, (B, n)); b = rng.integers(0, 2, (B, n)); y = design(a, b, funcs)
    out = run(Ps, owner, inputs(a, b, kind), [3 * len(owner)])[0][:, di]; p = (out > 0).numpy().astype(int)
    return float((p == y).all(1).mean()), float((p == y).mean())


def train():
    name = f"board_{FUNC}_{'labelled' if LABEL else 'ported' if PORTS else 'bare'}_s{SEED}"; torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100)
    net = W2.Vol(SEED); P0 = port(); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, W2.STEPS + 1):
        if PORTS:
            k = int(rng.integers(1, 3)); cuts = sorted(rng.choice(np.arange(1, 8), k, replace=False).tolist()); L = np.diff([0] + cuts + [8]).tolist(); segs = [(1, n) for n in L]
        else: segs = [(1, 8)]
        owner, kind, di = layout(segs, PORTS); a = rng.integers(0, 2, (W2.BATCH, 8)); b = rng.integers(0, 2, (W2.BATCH, 8)); y = torch.tensor(design(a, b, [FUNC] * 8), dtype=torch.float32)
        S = int(rng.integers(20, 29)); l1, l2 = run([P0, params(net)], owner, inputs(a, b, kind), [S, S + 8], W2.NOISE)
        loss = (Fn.binary_cross_entropy_with_logits(l1[:, di], y) + Fn.binary_cross_entropy_with_logits(l2[:, di], y)) / 2
        if LABEL:                                                     # the port's meaning: read out with the reference's own answer weights, a frozen
            pi = [t for t, k in enumerate(kind) if k == 'p']; nd = [kind[:t].count('d') for t in pi]   # adder slice fed 1, 0 answers "not c"
            yp = torch.tensor(1 - chain(a, b, [FUNC] * 8)[:, nd], dtype=torch.float32)
            loss = loss + (Fn.binary_cross_entropy_with_logits(l1[:, pi], yp) + Fn.binary_cross_entropy_with_logits(l2[:, pi], yp)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 500 == 0 or step == 1:
            acc = float(((l1[:, di] > 0).float() == y).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc))
            print(f'{name} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    Ps = [P0, params(net, True)]; ev = {}
    for n in (8, 16, 32):
        g = np.random.default_rng(999 + n)
        ev[f'alone_{n}'] = exact(Ps, [(1, n)], [FUNC] * n, False, n, g)[0]
        ev[f'ports_every4_{n}'] = exact(Ps, [(1, 4)] * (n // 4), [FUNC] * n, True, n, g)[0]
        print(f"{name} {n} bits: alone {ev[f'alone_{n}']:.3f}  with a port every 4 bits {ev[f'ports_every4_{n}']:.3f}", flush=True)
    json.dump(dict(name=name, func=FUNC, ported=PORTS, seed=SEED, steps=W2.STEPS, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{name}.pt')


def boards():
    P0 = port(); pool = {}
    for f in ('add', 'sub'):
        for kind in ('labelled', 'ported', 'bare'):
            for s in (1, 2, 3):
                fn = f'{HERE}/runs/board_{f}_{kind}_s{s}.pt'
                if os.path.exists(fn): net = W2.Vol(s); net.load_state_dict(torch.load(fn)['state']); pool[(f, kind, s)] = params(net, True)
    out = []; g = np.random.default_rng(5)
    for kind in ('labelled', 'ported', 'bare'):
        names = [k for k in pool if k[1] == kind]
        for n in (16, 32):
            for i in range(40):
                while True:
                    pick = [names[j] for j in g.integers(0, len(names), n // 4)]
                    if len(set(pick)) > 1: break
                Ps = [P0] + [pool[k] for k in pick]; segs = [(j + 1, 4) for j in range(len(pick))]; funcs = sum([[k[0]] * 4 for k in pick], [])
                for join in ('port', 'direct'):
                    e, bit = exact(Ps, segs, funcs, join == 'port', n, np.random.default_rng(1000 * i + n)); out.append(dict(parts=kind, n=n, board=i, join=join, pick=[f'{k[0]}{k[2]}' for k in pick], exact=e, bits=bit))
                print(f"{kind} parts, {n} bits, board {i:2d} {' '.join(f'{k[0]}{k[2]}' for k in pick):40s} through ports {out[-2]['exact']:.2f}  direct {out[-1]['exact']:.2f}", flush=True)
            # same part everywhere (reference), through ports
            for k in names:
                e, bit = exact([P0, pool[k]], [(1, 4)] * (n // 4), [k[0]] * n, True, n, np.random.default_rng(77 + n)); out.append(dict(parts=kind, n=n, board=f'same {k[0]}{k[2]}', join='port', pick=[f'{k[0]}{k[2]}'], exact=e, bits=bit))
    json.dump(out, open(f'{HERE}/results/board_boards.json', 'w'), indent=1)
    for kind in ('labelled', 'ported', 'bare'):
        for n in (16, 32):
            for join in ('port', 'direct'):
                e = np.array([o['exact'] for o in out if o['parts'] == kind and o['n'] == n and o['join'] == join and isinstance(o['board'], int)])
                print(f'{kind} parts {n} bits joined {join:6s}: {len(e)} boards, >= 0.9 exact in {int((e >= .9).sum())}, median {np.median(e):.2f}', flush=True)


if __name__ == '__main__':
    boards() if os.environ.get('BOARD') else train()
