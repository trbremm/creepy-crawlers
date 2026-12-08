"""Gait wave along a chain of segment volumes joined through ports (owner, 2026-12-08: Life "lacks the strongest suit of our method";
chose: "Gait wave along a segment chain"). Toward the crawler: a body of segments passing a travelling wave from head to tail.

PARTS are open chains of slices exactly as board.py (one slice repeated, 16 points, one number per point, positions learned, distance
bands + axis term, listener's curves). One slice = one body segment. Time is the settle step ("tick"). A CLOCK drives the head: the
first slice's input channel 0 is sin(2 pi t / P + phase) (P = 12..24 ticks, random per sequence); every slice gets channel 1 = +1 (present).
Each segment must output the wave of the segment before it, LAG ticks later:
  body   - y_i(t) = y_{i-1}(t - LAG)               (y_{-1} = the clock)
  invert - y_i(t) = -y_{i-1}(t - LAG)              (anti-phase: alternate sides, as left/right legs)
So a body of n segments shows a wave travelling tail-wards at one segment per LAG ticks. Nothing here ever rests: a part must follow its
input all the time, which is the condition found for composition on 2026-12-07 (LOG 20:35-05:40).
PORT: two consecutive copies of one frozen slice of a reference body part (`gait_body_ref`, trained bare, seed 0), fed channel 0 = 0 and
channel 1 = +1; it passes the wave on like any body segment (LAG per port slice, no flip). Two slices thick, so parts on either side are out of
each other's reach (>= 2 apart; reach 1.6): they can only talk through it (the insulation found necessary on 2026-12-07). LABEL: port slices
are read out with the reference's own answer weights and must show the designed wave (fixes the code's meaning, as board.py LABEL=1).
  python gait.py ref                                  -> runs/gait_body_ref.pt
  JOB=body|invert PORTS=1|0 SEED=1..3 python gait.py  -> runs/gait_<job>_<ported|bare>_s<seed>.pt, results/gait_<...>.json
  python gait.py boards                               -> results/gait_boards.json
  SEED=1..3 python gait.py restore                    -> runs/gait_restore_s<seed>.pt: a RESTORING port slice (LOG 2026-12-08 09:41)
  python gait.py rboards                              -> results/gait_rboards.json: sandwich parts through the reference port vs restorers
Score: a segment is FOLLOWED when its output, over the ticks after the wave can have reached it (+6), is within RMSE 0.25 of the design;
a board's score is the share of followed segments (and whether the tail segment is followed)."""
import os, sys, json, time, math
import numpy as np, torch, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import board as Bd                                    # sets D=1, AXIS=1, GEO=cyl_open
W2 = Bd.W2; K = Bd.K
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
JOB, PORTS, SEED = os.environ.get('JOB', 'body'), int(os.environ.get('PORTS', '1')), int(os.environ.get('SEED', '1'))
WAVE = os.environ.get('WAVE', 'sine')      # sine or square (a gait's on/off phases; saturating units can restore a square level)
LAG, NSEG, PW, STEPS, BATCH = int(os.environ.get('LAG', '2')), int(os.environ.get('NSEG', '6')), 2, int(os.environ.get('STEPS', '3000')), 32
TAIL, WARM, TOL = 36, 6, 0.25
MAXPORTS = int(os.environ.get('MAXPORTS', '1'))   # ports per training chain: 1..MAXPORTS at random inner places
TAG = os.environ.get('TAG', ''); REFNAME = f'gait_body_ref{TAG}'                         # ticks run after the wave reaches the tail; ticks skipped after arrival; RMSE bound


def run_t(Ps, owner, clock, T, noise=0.0):
    """Ps: part dicts; owner[t] part index of slice t; clock [B, T] head input per tick. -> read-outs [B, T(ticks), S(slices)]"""
    S = len(owner); N = S * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K; o = torch.tensor(owner)[sl]
    st = lambda key: torch.stack([p[key] for p in Ps])
    r, th, z = st('r')[o, pt], st('th')[o, pt], st('z')[o, pt]; s = sl.float() + z; I, J = Bd.pairs(S)
    dz = s[J] - s[I]; dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    w = (bd * st('B')[o[I]]).sum(1) + (bd * st('G')[o[I]]).sum(1) * dz / d
    W = torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce() if S > 24 else torch.zeros(N, N).index_put((I, J), w)
    gin = st('gin')[o, pt]; base = gin[:, 1] + st('bias')[o, pt]; head = (sl == 0).float() * gin[:, 0]
    Aself = st('A')[o]; ro = st('ro')[o, pt]; c = st('c')[torch.tensor(owner)]
    h = torch.zeros(clock.shape[0], N); out = []
    for t in range(T):
        heard = (W @ h.T).T if W.is_sparse else h @ W.T
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(Aself * h + heard + base + clock[:, t:t + 1] * head)
        if noise: h = h + noise * torch.randn_like(h)
        out.append((h * ro).reshape(len(clock), S, K).sum(-1) + c)
    return torch.stack(out, 1)


def layout(segs, ports):
    """segs: [(part index, n slices, job)]; part 0 is the port. -> owner, per-slice job ('body' / 'invert' / 'port'), data slice indices"""
    owner, jobs = [], []
    for i, (p, n, job) in enumerate(segs):
        if i and ports: owner += [0] * PW; jobs += ['port'] * PW
        owner += [p] * n; jobs += [job] * n
    return owner, jobs, [t for t, j in enumerate(jobs) if j != 'port']


def make_clock(B, T, rng, damage=False):
    P = torch.tensor(rng.uniform(12, 24, B), dtype=torch.float32)[:, None]; ph = torch.tensor(rng.uniform(0, 2 * math.pi, B), dtype=torch.float32)[:, None]
    x = 2 * math.pi * torch.arange(T)[None] / P + ph; c = wave(x)
    if damage:      # RESTORE training: wrong amplitude (0.3-1.5) and a second harmonic (0-0.3, random phase) at the head
        amp = torch.tensor(rng.uniform(0.3, 1.5, B), dtype=torch.float32)[:, None]; h2 = torch.tensor(rng.uniform(0, 0.3, B), dtype=torch.float32)[:, None]
        c = amp * (c + h2 * torch.sin(2 * x + torch.tensor(rng.uniform(0, 2 * math.pi, B), dtype=torch.float32)[:, None]))
    return P, ph, c


def wave(x): return torch.sin(x) if WAVE == 'sine' else torch.sign(torch.sin(x))


def design(P, ph, jobs, T):
    """designed output of every slice per tick [B, T, S] and the tick from which it counts (arrival + WARM)"""
    sign, lag, Y, start = 1.0, 0, [], []
    for j in jobs:
        lag += LAG; sign = -sign if j == 'invert' else sign
        Y.append(sign * wave(2 * math.pi * (torch.arange(T)[None] - lag) / P + ph)); start.append(lag + WARM)
    return torch.stack(Y, 2), start


def mask(start, T):
    return (torch.arange(T)[:, None] >= torch.tensor(start)[None]).float()            # [T, S]


@torch.no_grad()
def score(Ps, segs, ports, rng, B=64):
    owner, jobs, di = layout(segs, ports); T = len(owner) * LAG + WARM + TAIL; P, ph, clock = make_clock(B, T, rng)
    Y, start = design(P, ph, jobs, T); out = run_t(Ps, owner, clock, T); m = mask(start, T)
    rmse = torch.sqrt((((out - Y) ** 2) * m[None]).sum((0, 1)) / (m.sum(0) * B))[di]       # per data slice
    ok = (rmse < TOL).float(); fr, amp = phase_free(out, P, ph, jobs, start, T); okf = (fr[di] < TOL).float(); pe = phase_err(out, P, ph, jobs, start, T)
    return dict(followed=float(ok.mean()), tail=bool(ok[-1] > 0), rmse_tail=float(rmse[-1]), rmse_median=float(rmse.median()), n=len(di),
                followed_pf=float(okf.mean()), tail_pf=bool(okf[-1] > 0), amp_tail=float(amp[di][-1]), amp_median=float(amp[di].median()), phase_tail=float(pe[di][-1]))


def _fit(out, P, ph, jobs, start, T):
    """per slice and sequence: least-squares fit out ~ a*design + b*quadrature over the counted ticks -> a, b [B, S], mask"""
    t = torch.arange(T)[None].float(); A, Bq = [], []; m = mask(start, T)
    sign, lag = 1.0, 0
    for k, j in enumerate(jobs):
        lag += LAG; sign = -sign if j == 'invert' else sign; x = 2 * math.pi * (t - lag) / P + ph
        d, q, w = sign * torch.sin(x), sign * torch.cos(x), m[:, k][None]
        A.append((out[:, :, k] * d * w).sum(1) / (d * d * w).sum(1)); Bq.append((out[:, :, k] * q * w).sum(1) / (q * q * w).sum(1))
    return torch.stack(A, 1), torch.stack(Bq, 1), m


def phase_free(out, P, ph, jobs, start, T):
    """RMSE against a unit sine at the best phase (per slice and sequence), and the median fitted amplitude per slice"""
    a, b, m = _fit(out, P, ph, jobs, start, T); phi = torch.atan2(b, a); t = torch.arange(T)[None].float(); R = []
    sign, lag = 1.0, 0
    for k, j in enumerate(jobs):
        lag += LAG; sign = -sign if j == 'invert' else sign; y = sign * torch.sin(2 * math.pi * (t - lag) / P + ph + phi[:, k:k + 1]); w = m[:, k][None]
        R.append(torch.sqrt((((out[:, :, k] - y) ** 2) * w).sum() / (w.sum() * out.shape[0])))
    return torch.stack(R), torch.sqrt(a * a + b * b).median(0).values


def phase_err(out, P, ph, jobs, start, T):
    a, b, _ = _fit(out, P, ph, jobs, start, T); return (torch.atan2(b, a) * 180 / math.pi).median(0).values


def load(name, seed):
    net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/{name}.pt', map_location='cpu')['state']); return Bd.params(net, True)


def train(name, job, ports, seed, P0=None):
    torch.manual_seed(seed); rng = np.random.default_rng(seed + 100); net = W2.Vol(seed); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        if ports == 3:      # RESTORE: reference stretch -> this slice twice (the port) -> reference stretch; head damaged, design clean
            segs = [(0, int(rng.integers(2, 7)), 'port'), (1, PW, 'body'), (0, int(rng.integers(2, 5)), 'port')]
            owner, jobs, _ = layout(segs, False); T = len(owner) * LAG + WARM + 24; P, ph, clock = make_clock(BATCH, T, rng, True)
            Y, start = design(P, ph, jobs, T); out = run_t([P0, Bd.params(net)], owner, clock, T, W2.NOISE); m = mask(start, T)
            keep = list(range(segs[0][1], len(owner)))
            loss = (((out - Y) ** 2) * m[None])[:, :, keep].sum() / (m[:, keep].sum() * BATCH)
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
            if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{name} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
            continue
        if ports == 2:      # SANDWICH: the part sits between stretches of the frozen reference (owner 0), so it must read the reference's
            # code at its input and write it at its output: one code for every part, by construction
            n = int(rng.integers(NSEG // 2, NSEG + 1)); b = int(rng.integers(PW, 2 * PW + 1))
            segs = ([(0, int(rng.integers(PW, 2 * PW + 1)), 'port')] if rng.random() < 0.5 else []) + [(1, n, job), (0, b, 'port')]
        elif ports:
            k = int(rng.integers(1, MAXPORTS + 1)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist())
            segs = [(1, n, job) for n in np.diff([0] + cuts + [NSEG]).tolist()]
        else: segs = [(1, NSEG, job)]
        owner, jobs, di = layout(segs, ports == 1); T = len(owner) * LAG + WARM + 24; P, ph, clock = make_clock(BATCH, T, rng)
        Y, start = design(P, ph, jobs, T); out = run_t(([P0] if ports else [params_dummy(net)]) + [Bd.params(net)], owner, clock, T, W2.NOISE); m = mask(start, T)
        keep = di + ([t for t, j in enumerate(jobs) if j == 'port'] if ports else [])        # LABEL: port slices must show the design too
        loss = (((out - Y) ** 2) * m[None])[:, :, keep].sum() / (m[:, keep].sum() * BATCH)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{name} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{name}.pt'); return Bd.params(net, True), hist, time.time() - t0


def params_dummy(net): return Bd.params(net)           # slot 0 unused when there is no port


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'train'
    if cmd == 'ref':
        p, hist, sec = train(REFNAME, 'body', False, 0)
        ev = {n: score([p, p], [(1, n, 'body')], False, np.random.default_rng(900 + n)) for n in (6, 24, 96)}
        json.dump(dict(name=REFNAME, wave=WAVE, lag=LAG, nseg=NSEG, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/{REFNAME}.json', 'w'), indent=1); print(json.dumps(ev)); return
    if cmd == 'boards': return boards()
    if cmd == 'rboards': return rboards()
    if cmd == 'restore': return restore_main()
    P0 = load(REFNAME, 0); name = f"gait_{JOB}_{['bare', 'ported', 'sandwich'][PORTS]}_s{SEED}{TAG}"
    p, hist, sec = train(name, JOB, PORTS, SEED, P0); ev = {}
    for n in (6, 24, 96):
        g = np.random.default_rng(900 + n); ev[f'alone_{n}'] = score([P0, p], [(1, n, JOB)], False, g)
        ev[f'ports_every6_{n}'] = score([P0, p], [(1, 6, JOB)] * (n // 6), True, g)
    for k, v in ev.items(): print(name, k, v, flush=True)
    json.dump(dict(name=name, job=JOB, ported=PORTS, seed=SEED, lag=LAG, steps=STEPS, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


def boards():
    P0 = load(REFNAME, 0); pool = {}
    for job in ('body', 'invert'):
        for kind in ('sandwich', 'ported', 'bare'):
            for s in (1, 2, 3):
                fn = f'gait_{job}_{kind}_s{s}{TAG}'
                if not os.path.exists(f'{HERE}/runs/{fn}.pt'): continue
                ok = json.load(open(f'{HERE}/results/{fn}.json'))['test']['alone_24']['followed'] == 1.0   # parts that failed alone are left out
                if ok: pool[(job, kind, s)] = load(fn, s)
                else: print('left out (fails alone at 24 segments):', fn)
    out = []; g = np.random.default_rng(5)
    for kind in ('sandwich', 'ported', 'bare'):
        names = [k for k in pool if k[1] == kind]
        if len(names) < 2: continue
        for n in (24, 96):
            for i in range(20):
                while True:
                    pick = [names[j] for j in g.integers(0, len(names), n // 6)]
                    if len(set(pick)) > 1: break
                Ps = [P0] + [pool[k] for k in pick]; segs = [(j + 1, 6, k[0]) for j, k in enumerate(pick)]
                for join in ('port', 'direct'):
                    r = score(Ps, segs, join == 'port', np.random.default_rng(1000 * i + n), B=32); out.append(dict(parts=kind, segments=n, board=i, join=join, pick=[f'{k[0][0]}{k[2]}' for k in pick], **r))
                print(f"{kind} {n} board {i:2d} through ports: followed {out[-2]['followed']:.2f} tail {out[-2]['tail']}  direct: {out[-1]['followed']:.2f} tail {out[-1]['tail']}", flush=True)
    json.dump(out, open(f'{HERE}/results/gait_boards{TAG}.json', 'w'), indent=1)
    for kind in ('sandwich', 'ported', 'bare'):
        for n in (24, 96):
            for join in ('port', 'direct'):
                e = [o for o in out if o['parts'] == kind and o['segments'] == n and o['join'] == join]
                if e: print(f"{kind} {n} {join}: {len(e)} boards, all segments followed in {sum(o['followed'] == 1 for o in e)}, tail followed in {sum(o['tail'] for o in e)}, median share {np.median([o['followed'] for o in e]):.2f}", flush=True)


@torch.no_grad()
def restore_test(P0, R, rng, B=64):
    """reference 4 -> port (R, 2 slices) -> reference 6; head amplitude a in 0.3..1.5 (pure sine): amplitude and RMSE at the port and after"""
    out = {}
    for a in (0.3, 0.5, 0.75, 1.0, 1.25, 1.5):
        segs = [(0, 4, 'port'), (1, PW, 'body'), (0, 6, 'port')]; owner, jobs, _ = layout(segs, False); T = len(owner) * LAG + WARM + TAIL
        P, ph, clock = make_clock(B, T, rng); clock = a * clock; Y, start = design(P, ph, jobs, T); o = run_t([P0, R], owner, clock, T)
        fr, amp = phase_free(o, P, ph, jobs, start, T); pe = phase_err(o, P, ph, jobs, start, T)
        out[str(a)] = dict(amp_in=round(float(amp[3]), 3), amp_port=round(float(amp[5]), 3), amp_end=round(float(amp[-1]), 3), phase_end=round(float(pe[-1]), 1), rmse_pf_end=round(float(fr[-1]), 3))
    return out


def restore_main():
    P0 = load(REFNAME, 0); name = f'gait_restore_s{SEED}{TAG}'
    p, hist, sec = train(name, 'body', 3, SEED, P0); ev = restore_test(P0, p, np.random.default_rng(77)); ev_ref = restore_test(P0, P0, np.random.default_rng(77))
    for k in ev: print(name, 'head amp', k, 'restorer', ev[k], ' reference port', ev_ref[k], flush=True)
    json.dump(dict(name=name, seed=SEED, lag=LAG, steps=STEPS, hist=hist, test=ev, test_reference_port=ev_ref, minutes=sec / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


def rboards():
    """the round-3 sandwich parts on random boards (same boards for every port, paired). Ports, written as slices of (reference | restorer):
    ref = 2 reference slices (round 3); ref6 = 6 reference slices (length control); restore_sK = 2 restorer slices alone;
    pad_sK = 2 reference + 2 restorer + 2 reference (the restorer only ever met reference slices in training, LOG 2026-12-08 09:41)"""
    P0 = load(REFNAME, 0); pool = {(j, s): load(f'gait_{j}_sandwich_s{s}{TAG}', s) for j in ('body', 'invert') for s in (1, 2, 3)}; names = list(pool)
    ports = {'ref': [('ref', PW)], 'ref6': [('ref', 3 * PW)]}; R = {}
    for s in (1, 2, 3):
        if os.path.exists(f'{HERE}/runs/gait_restore_s{s}{TAG}.pt'):
            R[s] = load(f'gait_restore_s{s}{TAG}', s); ports[f'restore_s{s}'] = [(s, PW)]; ports[f'pad_s{s}'] = [('ref', PW), (s, PW), ('ref', PW)]
    out = []; g = np.random.default_rng(5)
    for n in (24, 96):
        for i in range(20):
            while True:
                pick = [names[j] for j in g.integers(0, len(names), n // 6)]
                if len(set(pick)) > 1: break
            for pn, spec in ports.items():
                Ps = [P0] + [pool[k] for k in pick] + [R[s] for s in R]; ridx = {s: len(pick) + 1 + j for j, s in enumerate(R)}; segs = []
                for j, k in enumerate(pick):
                    if j: segs += [(0 if who == 'ref' else ridx[who], w, 'port') for who, w in spec]
                    segs.append((j + 1, 6, k[0]))
                r = score(Ps, segs, False, np.random.default_rng(1000 * i + n), B=32)
                out.append(dict(port=pn, segments=n, board=i, pick=[f'{k[0][0]}{k[1]}' for k in pick], **r))
                print(f"{n} board {i:2d} {pn:11s} followed {r['followed']:.2f} phase-free {r['followed_pf']:.2f} tail amp {r['amp_tail']:.2f} phase {r['phase_tail']:+.0f}", flush=True)
    fn = f'{HERE}/results/gait_rboards{TAG}.json'
    if os.path.exists(fn): fn = fn.replace('.json', '_r2.json')                       # never overwrite an earlier result file
    json.dump(out, open(fn, 'w'), indent=1)
    for n in (24, 96):
        for pn in ports:
            e = [o for o in out if o['segments'] == n and o['port'] == pn]
            print(f"{n} {pn}: {len(e)} boards; strict: all followed {sum(o['followed'] == 1 for o in e)}, median share {np.median([o['followed'] for o in e]):.2f}; "
                  f"phase-free: all followed {sum(o['followed_pf'] == 1 for o in e)}, median share {np.median([o['followed_pf'] for o in e]):.2f}; "
                  f"tail amp median {np.median([o['amp_tail'] for o in e]):.2f}, tail phase median {np.median([o['phase_tail'] for o in e]):+.0f} deg", flush=True)


if __name__ == '__main__':
    main()
