"""Twist join on the tentacle (owner 2026-12-08, "yes" to: "start the twist join so each segment feels where along it the prey is").

The field port's arrow per segment has said (side x spot, 0): its length is how close the touch is, its sign the side, and its second
direction was unused. Here the arrow is TURNED by where the touch sits relative to the segment's centre (the twist join of the multiplier
work, LOG 14:20 / 14:39: multiply by a turn):
  m_k = side * g_k * (cos phi_k, sin phi_k),   phi_k = PHI * clip((z_touch - z_k) / W, -1, 1),   PHI = pi / 3, W = 0.1 m
so a segment can tell "the touch is below my centre, 3 cm down" from "above, 3 cm up", not only "near". (phi stays within +-60 deg so the
side, the sign of the arrow's first direction, is never lost.)
Sender: the drum skin (tentskin_drum.py). Its heat-kernel spread of the pressed stretch q s, and of q s z (the first moment), give at every
place the local centre of the touch z_hat = spread(q s z) / spread(q s); phi_k uses z_hat at the segment's centre. Hand-written geometry,
like the spread itself; nothing new is trained in the skin.
Receiver: a fresh field-port bend cell (tentfield.Net, same size), copied from the scale-free rule by DAgger exactly as tentfield.bend,
then the same careful ES as tentfield_es (ETAG _2 settings), with the turned arrow in place of the plain one.
  SEED=1 python tenttwist.py bend       -> runs/ttwist_bend_<s>.pt, results/feel/ttwist_bend_<s>.json
  SEED=1 PROCS=4 CHECK=1 SIG=0.005 ESLR=0.002 K=12 GENS=30 python tenttwist.py es  -> runs/ttwist_bend_<s>_es{,_best}.pt
  python tenttwist.py boards            -> results/feel/ttwist_boards.json
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('PRESS', '2')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentskin as K, tentskin_drum as D   # tentskin imports tentfeel first (muscle settings)
import tentport as T, tentcomb as C, tentfeel as F, tentacle as tt, tentfield as TF
import torch, torch.nn as nn
E = os.environ.get
OUT = T.OUT; W = T.W; PHI = math.pi / 3


def turned(n, zt, side, zhat=None):
    """the turned arrow per segment (n, 2); zhat (n,) = the touch centre as seen at each segment (default: the true one)"""
    z = (np.arange(n) + 0.5) * tt.LENGTH / n; g = np.exp(-0.5 * ((z - zt) / W) ** 2); zh = zt if zhat is None else zhat
    ph = PHI * np.clip((zh - z) / W, -1, 1); return (side * g[:, None] * np.stack([np.cos(ph), np.sin(ph)], 1)).astype(np.float32)


def field_twist(n, I):
    if I is None: return np.zeros((n, 2), np.float32)
    return turned(n, (I['seg'] + I['along']) * tt.LENGTH / n, I['side'])


def plan_episode(n, p, rng):
    """as tentport.plan_episode (same rng calls): half on at once, a quarter late, a quarter first pointing at a wrong touch"""
    u = rng.random(); on = 0; wrong = None; wI = None
    if u >= 0.5:
        on = int(rng.uniform(0.1, 0.5) / F.DTT)
        if u >= 0.75:
            segs = [k for k in F.SEGS if k != p['seg']]; wI = dict(seg=int(rng.choice(segs)), along=float(rng.uniform(0.15, 0.85)), side=int(rng.choice([-1, 1]))); wrong = field_twist(n, wI)
    return T.Schedule(n, field_twist(n, p), on, wrong), T.Teacher(lambda t: p if t >= on else wI)


def bend():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); rng = np.random.default_rng(seed + 6600); net = TF.Net(); opt = torch.optim.Adam(net.parameters(), lr=3e-3)
    SIZES = (8, 12, 16); NOISE = 0.05; data = {n: [] for n in SIZES}; hist = []; t0 = time.time(); ITER, EPI, STEPS = int(E('ITER', '8')), int(E('EPI', '40')), int(E('STEPS', '300'))
    for it in range(ITER):
        beta = 1.0 if it == 0 else max(0.0, 0.5 - 0.1 * it)
        for n in SIZES:
            C.set_n(n)
            for p in C.touches(n, EPI, seed * 100_000 + it * 1000 + n + 7):
                sch, tea = plan_episode(n, p, rng); R = TF.Recorder(net if it else None, sch, tea, beta, rng, NOISE); F.episode(p, R)
                data[n].append((np.array(R.S, np.float32), np.array(R.Pt, np.float32), np.array(R.A, np.float32)))
        for k in range(STEPS):
            n = SIZES[k % len(SIZES)]; idx = rng.choice(len(data[n]), min(16, len(data[n])), replace=False)
            S = torch.tensor(np.stack([data[n][i][0] for i in idx])); Pt = torch.tensor(np.stack([data[n][i][1] for i in idx])); A = torch.tensor(np.stack([data[n][i][2] for i in idx]))
            Pt = Pt + NOISE * torch.randn_like(Pt); B, Tn = S.shape[:2]; up = down = torch.zeros(B, n, TF.M); sl = torch.full((B, n, 1), tt.LENGTH / n / 0.2); loss = 0.0
            for t in range(Tn):
                a, up, down = net.step(S[:, t], Pt[:, t], sl, up, down); loss = loss + ((torch.cat([a[..., 0], a[..., 1]], 1) - A[:, t]) ** 2).mean()
            loss = loss / Tn; opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        ev = {}
        for n in SIZES:
            C.set_n(n); ps = C.touches(n, 40, 66_000 + n); ev[n] = float(np.mean([F.episode(p, TF.RingCell(net, T.Schedule(n, field_twist(n, p))))['held'] for p in ps]))
        hist.append(dict(iter=it, loss=float(loss.detach()), held_true=ev)); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
        torch.save(net.state_dict(), f'{HERE}/runs/ttwist_bend_{seed}.pt')
    json.dump(dict(seed=seed, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/ttwist_bend_{seed}.json', 'w'), indent=1)


# ---------------------------------------------------------------- ES, as tentfield_es.py (ETAG _2 settings), with the turned arrow
def vec(net): return torch.cat([q.detach().flatten() for q in net.parameters()]).numpy().astype(np.float64)


def setv(net, v):
    i = 0
    for q in net.parameters(): k = q.numel(); q.data.copy_(torch.from_numpy(v[i:i + k].reshape(q.shape)).float()); i += k


def _score(args):
    v, n, p, nseed = args; torch.set_num_threads(1); C.set_n(n); net = TF.Net(); setv(net, v); rng = np.random.default_rng(nseed)
    r = F.episode(p, TF.RingCell(net, T.Schedule(n, field_twist(n, p)), noise=0.05, rng=rng))
    return float(r['held']) + 0.5 * float(r['caught']) + 0.2 * float(r['touching_end']) - float(r['launched'])


def es():
    from multiprocessing import Pool
    seed = int(E('SEED', '1')); net = TF.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/ttwist_bend_{seed}.pt', weights_only=True)); th = vec(net); npar = len(th)
    gens, pop, sig, lr, KK = int(E('GENS', '30')), int(E('POP', '12')), float(E('SIG', '0.005')), float(E('ESLR', '0.002')), int(E('K', '12'))
    sizes = [12, 16]; rng = np.random.default_rng(seed + 777); m = np.zeros(npar); v2 = np.zeros(npar); hist = []; t0 = time.time()
    chk = [(n, p) for n in sizes for p in C.touches(n, 30, 130_000 + n)]
    def check(pool, v): return float(np.mean(pool.map(_score, [(v, n, p, 50_000 + j) for j, (n, p) in enumerate(chk)])))
    with Pool(int(E('PROCS', '4'))) as pool:
        c0 = check(pool, th); best = (c0, th.copy(), -1); print(json.dumps(dict(check0=c0)), flush=True)
        for g in range(gens):
            jobs0 = [(n, p) for n in sizes for p in C.touches(n, KK, 120_000 + 1000 * seed + 10 * g + n)]
            eps = rng.standard_normal((pop, npar)); cands = [th + sig * e for e in eps] + [th - sig * e for e in eps] + [th]
            sc = np.array(pool.map(_score, [(c, n, p, 9_000 + g * 100 + j) for c in cands for j, (n, p) in enumerate(jobs0)])).reshape(len(cands), -1).mean(1)
            rk = np.argsort(np.argsort(sc[:-1])) / (2 * pop - 1) - 0.5; gr = (rk[:pop] - rk[pop:]) @ eps / (pop * sig)
            m = 0.9 * m + 0.1 * gr; v2 = 0.999 * v2 + 0.001 * gr ** 2; th = th + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v2 / (1 - 0.999 ** (g + 1))) + 1e-8)
            hist.append(dict(gen=g, centre=float(sc[-1]), mean=float(sc[:-1].mean()), max=float(sc[:-1].max())))
            if (g + 1) % 5 == 0 or g == gens - 1:
                c = check(pool, th); hist[-1]['check'] = c
                if c > best[0]: best = (c, th.copy(), g)
            print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
            setv(net, th); torch.save(net.state_dict(), f'{HERE}/runs/ttwist_bend_{seed}_es.pt')
        setv(net, best[1]); torch.save(net.state_dict(), f'{HERE}/runs/ttwist_bend_{seed}_es_best.pt')
    json.dump(dict(seed=seed, hist=hist, best_check=best[0], best_gen=best[2], check0=c0, seconds=round(time.time() - t0)), open(f'{OUT}/ttwist_es_{seed}.json', 'w'), indent=1)


# ---------------------------------------------------------------- the drum skin's turned arrow
@torch.no_grad()
def drum_twist(n, g, ps, S, flat=False):
    rng = np.random.default_rng(g + 900); sl = tt.LENGTH / n; X = []
    for p in ps: X.append(K.episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], rng.uniform(0.004, 0.025), rng))
    net = D.load(g); Kt, s, _ = D.kernel(S); zc, *_ = K.cells(S); zk = (np.arange(n) + 0.5) * sl; out = []
    for i in range(0, len(X), 100):
        x = torch.from_numpy(np.stack([a[-1:] for a in X[i:i + 100]]).astype(np.float32)); q, sd = net.qs(x[:, -1]); src = q * s; M = src.sum(1, keepdim=True) + 1e-6
        fx = (math.sqrt(2 * math.pi) * W * (src * sd) @ Kt.T / M / s).numpy(); m0 = (src @ Kt.T).numpy(); m1 = ((src * torch.tensor(zc, dtype=torch.float32)) @ Kt.T).numpy()
        zh = m1 / np.maximum(m0, 1e-9)
        for b in range(len(fx)):
            a = np.interp(zk, zc, fx[b]); zhk = np.interp(zk, zc, zh[b]); ph = 0 * zk if flat else PHI * np.clip((zhk - zk) / W, -1, 1)
            out.append(np.stack([a * np.cos(ph), a * np.sin(ph)], 1).astype(np.float32))
    return np.stack(out)


def _board(args):
    n, b, conds = args; C.set_n(n); torch.set_num_threads(1); ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); late = int(0.4 / F.DTT); out = {}
    nets = {}
    for c in conds:
        rx, fd = c.split('|')    # receiver: twist_es | twist_copy | old_es ; field: designed | flatdesigned | drum<g>_S<s>[_late|_flat]
        if rx not in nets:
            net = TF.Net(); path = {'twist_es': f'ttwist_bend_{b}_es_best', 'twist_copy': f'ttwist_bend_{b}', 'old_es': f'tfield_bend_{b}_es_2_best'}[rx]
            net.load_state_dict(torch.load(f'{HERE}/runs/{path}.pt', weights_only=True)); nets[rx] = net
        net = nets[rx]; on = 0
        if fd == 'designed': Q = np.stack([field_twist(n, p) for p in ps])
        elif fd == 'flatdesigned': Q = np.stack([TF.field_spot(n, p) for p in ps])
        else:
            parts = fd.split('_'); g = int(parts[0][4:]); S = float(parts[1][1:]); Q = drum_twist(n, g, ps, S, flat='flat' in parts); on = late if 'late' in parts else 0
        out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=on)))
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    jobs = []
    for n in (8, 12, 16, 24):
        for b in (1, 2, 3):
            cs = ['twist_es|designed', 'twist_copy|designed', 'twist_es|flatdesigned'] + [f'twist_es|drum{g}_S0.025' for g in (1, 2, 3)]
            if n in (16, 24): cs += [f'twist_es|drum{g}_S{S}' for g in (1, 2, 3) for S in (0.0125, 0.05)] + [f'twist_es|drum{g}_S0.025_flat' for g in (1, 2, 3)]
            if n == 24: cs += [f'twist_es|drum{g}_S0.025_late' for g in (1, 2, 3)]
            for i in range(0, len(cs), 3): jobs.append((n, b, cs[i:i + 3]))
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/ttwist_boards.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'bend': bend, 'es': es, 'boards': boards}[sys.argv[1]]()
