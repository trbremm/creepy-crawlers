"""Field port: a port language set by geometry, not learned (owner, 2026-12-08: "volumes having different languages"; chose "a language
nobody has to learn"). Design and predictions: LOG 2026-12-08 10:05.

A slice is a ring of K=16 points with places (r, th, z). Its FIELD is its dipole m = (2/K) sum_k h_k (cos th_k, sin th_k): where on the ring
the activity sits. It is computed from the points' places, with no trained read-out, so every part has the same words.
PARTS: as board.py / gait.py (one slice repeated, places + listener curves learned) but the learned read-out (ro, c) and the clock-input gain
are not used: a part's output at a slice is that slice's field; its input is what it hears.
FIELD SLICES (not trained): K points at even angles, r 0.6, z 0.5, state h_k = m_x cos th_k + m_y sin th_k, set every tick.
  clock slice (before the head): writes the clock's wave; port slice (between parts): writes the field the slice before it had one tick
  earlier. Each field slice counts as one slice of lag.
CODE=rot: m = (sin phi, cos phi) (the arrow turns); CODE=dip: m = (sin phi, 0) (the arrow swings along x).
  CODE=rot|dip JOB=body|invert SEED=1..3 python fieldport.py      -> runs/field_<code>_<job>_s<seed>.pt, results/field_<...>.json
  CODE=rot|dip python fieldport.py boards                         -> results/field_boards_<code>.json (pair table + random boards)
  PORT=ring ...: the port is a ring attractor (cos coupling RJ round the ring, input gain RG through the passive kernel); names end _ring
  PORT=passive ...: the port's points just hear the slice behind them through one fixed kernel (no read-and-write); names end _passive"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import board as Bd                                    # sets D=1, AXIS=1, GEO=cyl_open
W2 = Bd.W2; K = Bd.K
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
CODE, JOB, SEED = os.environ.get('CODE', 'rot'), os.environ.get('JOB', 'body'), int(os.environ.get('SEED', '1'))
PORT = os.environ.get('PORT', 'field')                      # field: read the arrow, write a clean pattern; passive: fixed points that just hear (LOG 2026-12-08 10:28)
RJ, RG = float(os.environ.get('RJ', '1.2')), float(os.environ.get('RG', '4.0'))   # ring port: ring coupling and input gain (pilot, LOG ring design)
SUF = '' if PORT == 'field' else f'_{PORT}'
NSEG, STEPS, BATCH, MAXPORTS = int(os.environ.get('NSEG', '12')), int(os.environ.get('STEPS', '4000')), 32, int(os.environ.get('MAXPORTS', '3'))
SUF += os.environ.get('TAG', '')                                # e.g. _n24: parts trained on 24-slice chains (LOG 2026-12-08 long stretches)
WARM, TAIL, TOL = 6, 36, 0.25
FTH = 2 * math.pi * torch.arange(K) / K                       # field slice: fixed even angles
FIELD = dict(r=torch.full((K,), 0.6), th=FTH, z=torch.full((K,), 0.5))


def layout(pieces, ports):
    """pieces: [(part index, n slices, job)]. -> kinds per slice: 'clock' | 'port' | (part index), jobs per slice (None for field slices)"""
    kinds, jobs = ['clock'], [None]
    for i, (p, n, job) in enumerate(pieces):
        if i and ports: kinds.append('port'); jobs.append('port')
        kinds += [p] * n; jobs += [job] * n
    return kinds, jobs


def run_t(Ps, kinds, clock, T, noise=0.0):
    """Ps: part param dicts; clock: (mx, my) each [B, T]. -> fields [B, T, S, 2] (every slice, incl. field slices)"""
    S = len(kinds); N = S * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K
    isf = torch.tensor([not isinstance(k, int) for k in kinds]); own = torch.tensor([k if isinstance(k, int) else 0 for k in kinds])
    fpt = isf[sl]; o = own[sl]; st = lambda key: torch.stack([p[key] for p in Ps])
    r = torch.where(fpt, FIELD['r'][pt], st('r')[o, pt]); th = torch.where(fpt, FIELD['th'][pt], st('th')[o, pt]); z = torch.where(fpt, FIELD['z'][pt], st('z')[o, pt])
    s = sl.float() + z; I, J = Bd.pairs(S)
    dz = s[J] - s[I]; dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    w = (bd * st('B')[o[I]]).sum(1) + (bd * st('G')[o[I]]).sum(1) * dz / d
    W = torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce() if S > 24 else torch.zeros(N, N).index_put((I, J), w)
    base = (st('gin')[o, pt][:, 1] + st('bias')[o, pt]); Aself = st('A')[o]
    cs = torch.stack([torch.cos(th), torch.sin(th)], 1) * (2.0 / K)                   # [N, 2] field read-out by place
    fw = torch.stack([torch.cos(th), torch.sin(th)], 1)                                # [N, 2] field write-out by place
    RC = torch.cos(FTH[:, None] - FTH[None]) * (2.0 / K)                               # ring port coupling
    ports = [i for i, k in enumerate(kinds) if k == 'port']; B = clock[0].shape[0]
    if PORT in ('passive', 'ring') and ports:      # fixed kernel: each port point hears the points behind it, exp(-(d/0.5)^2), rows sum to 1
        pi = torch.cat([torch.arange(p * K, (p + 1) * K) for p in ports]); dzp = s[None] - s[pi][:, None]
        dd = torch.sqrt((r[None] * torch.cos(th[None]) - r[pi][:, None] * torch.cos(th[pi][:, None])) ** 2 + (r[None] * torch.sin(th[None]) - r[pi][:, None] * torch.sin(th[pi][:, None])) ** 2 + dzp ** 2)
        Kp = torch.exp(-(dd / 0.5) ** 2) * ((dzp < 0) & (dd < W2.REACH)).float(); Kp = Kp / Kp.sum(1, keepdim=True).clamp(min=1e-6)
    h = torch.zeros(B, N); out = []; prev = torch.zeros(B, S, 2)
    for t in range(T):
        heard = (W @ h.T).T if W.is_sparse else h @ W.T
        hn = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(Aself * h + heard + base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        m = torch.zeros(B, S, 2); m[:, 0, 0], m[:, 0, 1] = clock[0][:, t], clock[1][:, t]
        if PORT == 'field':
            for p in ports: m[:, p] = prev[:, p - 1]                                 # port: field of the slice before, one tick earlier
        fset = (m.repeat_interleave(K, 1) * fw[None]).sum(-1)                          # [B, N]
        if PORT == 'passive' and ports: fset = fset.clone(); fset[:, pi] = 0.5 * h[:, pi] + 0.5 * h @ Kp.T
        if PORT == 'ring' and ports:     # RING ATTRACTOR: cos coupling round the ring (fixed), driven by what the port points hear behind them
            hp = h[:, pi].reshape(B, len(ports), K); ring = torch.einsum('kl,bpl->bpk', RC, hp).reshape(B, -1)
            fset = fset.clone(); fset[:, pi] = 0.5 * h[:, pi] + 0.5 * torch.tanh(RJ * ring + RG * (h @ Kp.T))
        h = torch.where(fpt[None], fset, hn)
        prev = (h[:, :, None] * cs[None]).reshape(B, S, K, 2).sum(2); out.append(prev)
    return torch.stack(out, 1)


def make_clock(B, T, rng):
    P = torch.tensor(rng.uniform(12, 24, B), dtype=torch.float32)[:, None]; ph = torch.tensor(rng.uniform(0, 2 * math.pi, B), dtype=torch.float32)[:, None]
    x = 2 * math.pi * torch.arange(T)[None] / P + ph
    return P, ph, (torch.sin(x), torch.cos(x) if CODE == 'rot' else torch.zeros_like(x))


def design(P, ph, jobs, T):
    """designed field per slice [B, T, S, 2] and the tick from which it counts"""
    sign, Y, Q, start = 1.0, [], [], []
    for lag, j in enumerate(jobs):
        if j == 'invert': sign = -sign
        x = 2 * math.pi * (torch.arange(T)[None] - lag) / P + ph
        Y.append(sign * torch.sin(x)); Q.append(sign * torch.cos(x) if CODE == 'rot' else torch.zeros_like(x)); start.append(lag + WARM)
    return torch.stack([torch.stack(Y, 2), torch.stack(Q, 2)], 3), start


def mask(start, T): return (torch.arange(T)[:, None] >= torch.tensor(start)[None]).float()


@torch.no_grad()
def score(Ps, pieces, ports, rng, B=64):
    kinds, jobs = layout(pieces, ports); T = len(kinds) + WARM + TAIL; P, ph, clock = make_clock(B, T, rng)
    Y, start = design(P, ph, jobs, T); out = run_t(Ps, kinds, clock, T); m = mask(start, T); di = [i for i, k in enumerate(kinds) if isinstance(k, int)]
    x, y = out[..., 0], Y[..., 0]
    rmse = torch.sqrt((((x - y) ** 2) * m[None]).sum((0, 1)) / (m.sum(0) * B))
    # phase-free on x: fit x ~ a*sin + b*cos of the design's own phase, compare with a unit sine at the fitted phase
    t = torch.arange(T)[None].float(); R, AMP, PH = [], [], []
    for k, j in enumerate(jobs):
        w = m[:, k][None]; sgn = Y[:, :, k, 0]; xs = 2 * math.pi * (t - k) / P + ph; sg = torch.sign((sgn * torch.sin(xs)).sum(1, keepdim=True) + 1e-9)
        d, q = sg * torch.sin(xs), sg * torch.cos(xs)
        a = (x[:, :, k] * d * w).sum(1) / (d * d * w).sum(1); b = (x[:, :, k] * q * w).sum(1) / (q * q * w).sum(1); phi = torch.atan2(b, a)
        yy = sg * torch.sin(xs + phi[:, None]); R.append(torch.sqrt((((x[:, :, k] - yy) ** 2) * w).sum() / (w.sum() * B)))
        AMP.append(torch.sqrt(a * a + b * b).median()); PH.append(phi.median() * 180 / math.pi)
    R, AMP, PH = torch.stack(R)[di], torch.stack(AMP)[di], torch.stack(PH)[di]; rm = rmse[di]
    ok, okf = (rm < TOL).float(), (R < TOL).float()
    return dict(followed=float(ok.mean()), tail=bool(ok[-1] > 0), followed_pf=float(okf.mean()), tail_pf=bool(okf[-1] > 0), rmse_tail=float(rm[-1]),
                amp_tail=float(AMP[-1]), phase_tail=float(PH[-1]), n=len(di))


def load(name, seed):
    net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/{name}.pt', map_location='cpu')['state']); return Bd.params(net, True)


def train(name, job, seed):
    torch.manual_seed(seed); rng = np.random.default_rng(seed + 100); net = W2.Vol(seed); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        k = int(rng.integers(0, MAXPORTS + 1)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
        pieces = [(0, n, job) for n in np.diff([0] + cuts + [NSEG]).tolist()]
        kinds, jobs = layout(pieces, True); T = len(kinds) + WARM + 24; P, ph, clock = make_clock(BATCH, T, rng)
        Y, start = design(P, ph, jobs, T); out = run_t([Bd.params(net)], kinds, clock, T, W2.NOISE); m = mask(start, T)
        di = [i for i, kk in enumerate(kinds) if isinstance(kk, int)]; nc = 2 if CODE == 'rot' else 1
        loss = (((out - Y)[..., :nc] ** 2) * m[None, :, :, None])[:, :, di].sum() / (m[:, di].sum() * BATCH * nc)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{name} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{name}.pt'); return Bd.params(net, True), hist, time.time() - t0


def boards():
    pool = {}
    for job in ('body', 'invert'):
        for s in (1, 2, 3):
            fn = f'field_{CODE}_{job}_s{s}{SUF}'
            if os.path.exists(f'{HERE}/runs/{fn}.pt'): pool[(job, s)] = load(fn, s)
    names = list(pool); res = dict(code=CODE, pairs=[], boards=[])
    learned = [k for k in names if json.load(open(f'{HERE}/results/field_{CODE}_{k[0]}_s{k[1]}{SUF}.json'))['test']['alone_12']['followed'] == 1.0]
    print('learned parts:', learned, flush=True)
    for a in names:
        for b in names:
            if a == b: continue
            for join in ('port', 'direct'):
                r = score([pool[a], pool[b]], [(0, 6, a[0]), (1, 6, b[0])], join == 'port', np.random.default_rng(3), B=32)
                res['pairs'].append(dict(a=f'{a[0]}{a[1]}', b=f'{b[0]}{b[1]}', join=join, both_learned=a in learned and b in learned, **r))
    for join in ('port', 'direct'):
        e = [p for p in res['pairs'] if p['join'] == join and p['both_learned']]
        print(f"pairs {join}: {len(e)} pairs of learned parts; phase-free 1.00 in {sum(p['followed_pf'] == 1 for p in e)}, strict 1.00 in {sum(p['followed'] == 1 for p in e)}", flush=True)
    g = np.random.default_rng(5); use = learned if len(learned) >= 2 else names
    for n in (24, 96):
        for i in range(20):
            while True:
                pick = [use[j] for j in g.integers(0, len(use), n // 6)]
                if len(set(pick)) > 1: break
            for join in ('port', 'direct'):
                r = score([pool[k] for k in pick], [(j, 6, k[0]) for j, k in enumerate(pick)], join == 'port', np.random.default_rng(1000 * i + n), B=32)
                res['boards'].append(dict(segments=n, board=i, join=join, pick=[f'{k[0][0]}{k[1]}' for k in pick], **r))
            print(f"{n} board {i:2d} port: strict {res['boards'][-2]['followed']:.2f} pf {res['boards'][-2]['followed_pf']:.2f} amp {res['boards'][-2]['amp_tail']:.2f} ph {res['boards'][-2]['phase_tail']:+.0f} | direct: pf {res['boards'][-1]['followed_pf']:.2f}", flush=True)
    fn = f'{HERE}/results/field_boards_{CODE}{SUF}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)
    for n in (24, 96):
        for join in ('port', 'direct'):
            e = [o for o in res['boards'] if o['segments'] == n and o['join'] == join]
            print(f"{CODE} {n} {join}: strict all {sum(o['followed'] == 1 for o in e)}/20 median {np.median([o['followed'] for o in e]):.2f}; phase-free all {sum(o['followed_pf'] == 1 for o in e)}/20 median {np.median([o['followed_pf'] for o in e]):.2f}; "
                  f"tail amp {np.median([o['amp_tail'] for o in e]):.2f} phase {np.median([o['phase_tail'] for o in e]):+.0f}", flush=True)


def long_bodies():
    """96-segment bodies of 2x48, 3x32, 4x24, 16x6 pieces drawn from the learned parts, joined through ports (LOG 2026-12-08 long stretches)"""
    pool = {}
    for job in ('body', 'invert'):
        for s in (1, 2, 3):
            fn = f'field_{CODE}_{job}_s{s}{SUF}'
            if os.path.exists(f'{HERE}/runs/{fn}.pt') and json.load(open(f'{HERE}/results/{fn}.json'))['test']['alone_12']['followed'] == 1.0: pool[(job, s)] = load(fn, s)
    names = list(pool); print('learned parts:', names, flush=True); res = []; g = np.random.default_rng(7)
    for npc in (2, 3, 4, 16):
        for i in range(20):
            while True:
                pick = [names[j] for j in g.integers(0, len(names), npc)]
                if len(set(pick)) > 1: break
            r = score([pool[k] for k in pick], [(j, 96 // npc, k[0]) for j, k in enumerate(pick)], True, np.random.default_rng(2000 * i + npc), B=32)
            res.append(dict(pieces=npc, board=i, pick=[f'{k[0][0]}{k[1]}' for k in pick], **r))
        e = [o for o in res if o['pieces'] == npc]
        print(f"{CODE}{SUF} 96 = {npc} x {96 // npc}: strict all {sum(o['followed'] == 1 for o in e)}/20 median {np.median([o['followed'] for o in e]):.2f}; phase-free all {sum(o['followed_pf'] == 1 for o in e)}/20 median {np.median([o['followed_pf'] for o in e]):.2f}; "
              f"tail amp {np.median([o['amp_tail'] for o in e]):.2f} phase {np.median([o['phase_tail'] for o in e]):+.0f}", flush=True)
    fn = f'{HERE}/results/field_long_{CODE}{SUF}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'boards': return boards()
    if len(sys.argv) > 1 and sys.argv[1] == 'long': return long_bodies()
    name = f'field_{CODE}_{JOB}_s{SEED}{SUF}'; p, hist, sec = train(name, JOB, SEED); ev = {}
    for n in (12, 24, 96):
        g = np.random.default_rng(900 + n); ev[f'alone_{n}'] = score([p], [(0, n, JOB)], False, g)
        if n > 12: ev[f'ports_every6_{n}'] = score([p], [(0, 6, JOB)] * (n // 6), True, g)
    for k, v in ev.items(): print(name, k, v, flush=True)
    json.dump(dict(name=name, code=CODE, job=JOB, seed=SEED, steps=STEPS, nseg=NSEG, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
