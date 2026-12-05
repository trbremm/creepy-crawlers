"""Rhythm school, part 3: Doppler as part of the pattern, and the lobe feeling its own movement (owner: "I want the frequency changing to be part
of the patterns learned. And I hope that the correlation/causality cognition will be able to associate its movement with it", LOG 2026-12-05).
  python rhythm3.py data                     busy-world ear streams WITH sound travel time (SOUNDC, default 30 m/s), plus the creature's own forward
                                             speed and turn rate per step                                       -> runs/rhythm3_data.npz
  KIND=coch MOT=1 SEED=1 python rhythm3.py   train a lobe (KIND tape | coch | mix | gru; MOT 1 = it also feels own speed and turning, 0 = not)
                                                                                                                -> runs/rhythm3_<kind>_m<MOT>_<seed>.pt, results/...json
  python rhythm3.py probe                    every trained lobe: preferred rhythm while approaching / standing / retreating -> results/rhythm3_probe.json
  python rhythm3.py test BRAIN               hearing brain skill_listen_<b>_cur with each lobe, Doppler world  -> results/rhythm3_test_<b>.json
Same school as rhythm.py / rhythm2.py (one lobe per ear, gate in (0,1) on that ear's raw loudness, trained to pass exactly the mate's part), but:
  * the world has Doppler: a chirp is heard as emitted d / c earlier (skills.SOUNDC). At 30 m/s and walking speeds up to ~5 m/s the heard rhythm
    of the mate (0.6 s) ranges ~0.51-0.72 s, overlapping the other chirpers' rhythms (0.45-0.8 s): rhythm alone becomes ambiguous;
  * with MOT=1 each lobe also gets the creature's own forward speed / 5 and turn rate / 2 every step (as an animal feels its own movement), so it
    can learn that its own motion shifts what it hears. MOT=0: the same lobe, motion inputs held at 0 (same numbers otherwise).
Lobes (all step-wise, the same code trains and runs inside the world): tape (cell inputs [now, then, now x then, v, w]), coch (resonator bank, cell
inputs [x, swing (2), size, x x swing, v, w]), mix (both, one gate), gru (16 units on [x, v, w])."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ.setdefault('SOUNDC', '30')
import skills as S
torch.set_num_threads(2)
E = os.environ.get
LB, HID, D, NPL, HC, K = 64, 8, 2, 24, 8, 5.0
PER = np.exp(np.linspace(np.log(0.3), np.log(1.2), NPL)); OM = 2 * np.pi / PER


class Tape(nn.Module):
    def __init__(s):
        super().__init__(); s.W1 = nn.Parameter(torch.randn(5, HID) * 0.5); s.b1 = nn.Parameter(torch.zeros(HID)); s.W2 = nn.Parameter(torch.randn(HID, D) * 0.3)
        s.lk = nn.Parameter(torch.tensor(1.0)); s.ro = nn.Parameter(torch.randn(LB, D) * 0.1)
    def init(s, B): return [torch.zeros(B, LB), torch.zeros(B, LB, D)]
    def step(s, x, m, st):
        hist, acc = st; B = x.shape[0]; hist = torch.cat([x[:, None], hist[:, :-1]], 1); now = x[:, None].expand(B, LB)
        f = torch.cat([torch.stack([now, hist, now * hist], 2), m[:, None, :].expand(B, LB, 2)], 2); c = torch.tanh(f @ s.W1 + s.b1) @ s.W2
        lam = torch.sigmoid(s.lk); acc = lam * acc + (1 - lam) * c; return (acc * s.ro).sum((1, 2)), [hist, acc]


class Coch(nn.Module):
    def __init__(s):
        super().__init__(); s.W1c = nn.Parameter(torch.randn(7, HC) * 0.5); s.b1c = nn.Parameter(torch.zeros(HC)); s.W2c = nn.Parameter(torch.randn(HC, D) * 0.3)
        s.lt = nn.Parameter(torch.tensor(0.0)); s.roc = nn.Parameter(torch.randn(NPL, D) * 0.1)
        s.register_buffer('cr', torch.tensor(np.cos(OM * S.DT), dtype=torch.float32)); s.register_buffer('sr', torch.tensor(np.sin(OM * S.DT), dtype=torch.float32))
    def init(s, B): return [torch.zeros(B, NPL), torch.zeros(B, NPL)]
    def step(s, x, m, st):
        re, im = st; B = x.shape[0]; dec = torch.exp(-S.DT / torch.exp(s.lt)); re2 = dec * (re * s.cr - im * s.sr); im2 = dec * (re * s.sr + im * s.cr)
        mag = torch.sqrt(re2 ** 2 + im2 ** 2 + 1e-6); xx = x[:, None].expand(B, NPL)
        f = torch.cat([torch.stack([xx, K * re2, K * im2, K * mag, xx * K * re2], 2), m[:, None, :].expand(B, NPL, 2)], 2); c = torch.tanh(f @ s.W1c + s.b1c) @ s.W2c
        return (c * s.roc).sum((1, 2)), [re2 + (1 - dec) * x[:, None], im2]


class GRUL(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRUCell(3, 16); s.o = nn.Linear(16, 1)
    def init(s, B): return [torch.zeros(B, 16)]
    def step(s, x, m, st): h = s.g(torch.cat([x[:, None], m], 1), st[0]); return s.o(h)[:, 0], [h]


class Lobe(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.kind = kind; s.parts = nn.ModuleList([Tape()] if kind == 'tape' else [Coch()] if kind == 'coch' else [Tape(), Coch()] if kind == 'mix' else [GRUL()])
        s.rb = nn.Parameter(torch.tensor(0.0))
    def init(s, B): return [p.init(B) for p in s.parts]
    def step(s, x, m, st):
        out, new = s.rb.expand(x.shape[0]), []
        for p, q in zip(s.parts, st): z, q2 = p.step(x, m, q); out = out + z; new.append(q2)
        return torch.sigmoid(out), new
    def forward(s, X, M):   # X: B, T; M: B, T, 2 -> gates B, T
        st = s.init(X.shape[0]); out = []
        for t in range(X.shape[1]): g, st = s.step(X[:, t], M[:, t], st); out.append(g)
        return torch.stack(out, 1)


def record(episodes=1500, seed0=900_000):
    rng = np.random.default_rng(3); brains = [(S.Brain(int(z['H'])), z['theta']) for z in (np.load(f'{HERE}/runs/skill_listen_{s}_cur.npz') for s in (1, 2, 3))]; X, Y, M = [], [], []
    for e in range(episodes):
        rec = []
        S.EAR_FILTER = lambda w, a: (rec.append((w['ear_raw'].copy(), w['ear_mate'].copy(), w['self_v'] / 5.0, w['self_w'] / 2.0)), a)[-1]
        L = float(rng.uniform(0, 3)); k = e % 4; b, th = brains[k % 3]
        S.run(b, th, 'listen', seed0 + e, noise=L, **(dict(policy='straight') if k == 3 else {})); S.EAR_FILTER = None
        r = np.array([q[0] for q in rec]); y = np.array([q[1] for q in rec]); mv = np.array([[q[2], q[3]] for q in rec])
        if len(r) < 300: pad = 300 - len(r); r, y, mv = np.pad(r, ((0, pad), (0, 0))), np.pad(y, ((0, pad), (0, 0))), np.pad(mv, ((0, pad), (0, 0)))
        for ear in (0, 1): X.append(r[:, ear]); Y.append(y[:, ear]); M.append(mv)
        if e % 300 == 0: print(f'recorded {e} episodes', flush=True)
    X, Y, M = np.array(X, np.float32), np.array(Y, np.float32), np.array(M, np.float32); np.savez(f'{HERE}/runs/rhythm3_data.npz', X=X, Y=Y, M=M)
    print('streams', X.shape, 'sound speed', S.SOUNDC, 'own speed mean', float(M[:, :, 0].mean() * 5), flush=True)


def data():
    z = np.load(f'{HERE}/runs/rhythm3_data.npz'); X, Y, M = (torch.tensor(z[k]) for k in ('X', 'Y', 'M')); te = torch.arange(len(X)) % 10 == 0
    return X[~te], Y[~te], M[~te], X[te], Y[te], M[te]


def separation(g, X, Y):
    mate = (Y > 0.05) & ((X - Y).abs() < 1e-6); dec = (X > 0.05) & (Y < 1e-6); return float(g[mate].mean() - g[dec].mean())


def evaluate(m, X, Y, M, mot):
    Mi = M if mot else torch.zeros_like(M)
    with torch.no_grad():
        g = m(X, Mi); out = dict(mse=float(((g * X - Y) ** 2).mean()), mse_none=float(((X - Y) ** 2).mean()), sep=separation(g, X, Y))
        gen = torch.Generator().manual_seed(0); P = torch.stack([torch.randperm(X.shape[1], generator=gen) for _ in range(len(X))])
        Xs, Ys, Ms = torch.gather(X, 1, P), torch.gather(Y, 1, P), torch.stack([torch.gather(Mi[:, :, j], 1, P) for j in (0, 1)], 2); out['sep_time_shuffled'] = separation(m(Xs, Ms), Xs, Ys)
        if mot:
            out['sep_motion_zeroed'] = separation(m(X, torch.zeros_like(M)), X, Y)
            rp = torch.randperm(len(M), generator=gen); out['sep_motion_from_other_stream'] = separation(m(X, M[rp]), X, Y)
    return out


def train():
    kind, mot, seed, steps = E('KIND', 'coch'), int(E('MOT', '1')), int(E('SEED', '1')), int(E('STEPS', '1500')); name = f'rhythm3_{kind}_m{mot}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    Xtr, Ytr, Mtr, Xte, Yte, Mte = data(); torch.manual_seed(seed); m = Lobe(kind); n = sum(p.numel() for p in m.parameters())
    opt = torch.optim.Adam(m.parameters(), lr=3e-3 if kind == 'gru' else 1e-2); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, mot=mot, seed=seed, steps=steps, nparams=n, soundc=S.SOUNDC)), flush=True)
    for it in range(steps + 1):
        if it % 250 == 0:
            with torch.no_grad(): g = m(Xte, Mte if mot else torch.zeros_like(Mte))
            ev = dict(step=it, mse=float(((g * Xte - Yte) ** 2).mean()), sep=separation(g, Xte, Yte)); hist.append(ev); print(f"step {it:5d}  mse {ev['mse']:.4f}  separation {ev['sep']:+.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        i = torch.randint(0, len(Xtr), (64,)); Mi = Mtr[i] if mot else torch.zeros_like(Mtr[i]); loss = ((m(Xtr[i], Mi) * Xtr[i] - Ytr[i]) ** 2).mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind, mot=mot), f'{HERE}/runs/{name}.pt'); ev = evaluate(m, Xte, Yte, Mte, mot)
    json.dump(dict(config=dict(kind=kind, mot=mot, seed=seed, steps=steps, nparams=n, soundc=S.SOUNDC), history=hist, test=ev, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: " + '  '.join(f'{k} {v:+.4f}' for k, v in ev.items()), flush=True)


def load(kind, mot, seed):
    m = Lobe(kind); m.load_state_dict(torch.load(f'{HERE}/runs/rhythm3_{kind}_m{mot}_{seed}.pt', weights_only=False)['state']); m.eval(); return m


def probe():
    """A single source ahead, chirping (0.15 s on) at heard period P for 6 s; the lobe told it moves at v m/s (forward), no turning.
    Mean gate over the last 3 s, per (v, P). Physics: approaching at 4 m/s in a 30 m/s medium hears 0.6 s as 0.53 s; retreating, 0.69 s."""
    Ps = np.round(np.arange(0.44, 0.85, 0.03), 2); vs = (-4.0, 0.0, 4.0); T = 300; out = {}
    t = np.arange(T) * S.DT; X = torch.tensor(np.stack([((t + 0.1) % P < 0.15) * 0.5 for P in Ps]), dtype=torch.float32)
    for kind in ('tape', 'coch', 'mix', 'gru'):
        for mot in (1, 0):
            for seed in (1, 2, 3):
                if not os.path.exists(f'{HERE}/runs/rhythm3_{kind}_m{mot}_{seed}.pt'): continue
                m = load(kind, mot, seed); row = {}
                for v in vs:
                    M = torch.zeros(len(Ps), T, 2); M[:, :, 0] = v / 5.0 * mot
                    with torch.no_grad(): g = m(X, M)[:, 150:].mean(1).numpy()
                    row[f'v{v:+g}'] = dict(gates=g.round(3).tolist(), preferred=float(Ps[int(np.argmax(g))]))
                out[f'{kind}_m{mot}_{seed}'] = row
                print(f'{kind} m{mot} {seed}: preferred heard period  retreating {row["v-4"]["preferred"]:.2f}  still {row["v+0"]["preferred"]:.2f}  approaching {row["v+4"]["preferred"]:.2f}', flush=True)
    json.dump(dict(periods=Ps.tolist(), speeds=vs, lobes=out), open(f'{HERE}/results/rhythm3_probe.json', 'w'), indent=1)


class Live:
    def __init__(s, kind, mot, seed): s.m, s.mot = load(kind, mot, seed), mot; s.st = None
    def __call__(s, w, a):
        if w['n'] == 1 or s.st is None: s.st = s.m.init(2)
        x = torch.tensor(np.asarray(a, np.float32)); mv = torch.tensor([[w['self_v'] / 5.0, w['self_w'] / 2.0]] * 2, dtype=torch.float32) * s.mot
        with torch.no_grad(): g, s.st = s.m.step(x, mv, s.st)
        return g.numpy().astype(float) * np.asarray(a)


def test(bseed):
    z = np.load(f'{HERE}/runs/skill_listen_{bseed}_cur.npz'); b, th = S.Brain(int(z['H'])), z['theta']; out = {}
    arms = dict(none=None, oracle=lambda w, a: w['ear_mate'])
    for kind in ('tape', 'coch', 'mix', 'gru'):
        for mot in (1, 0):
            for s in (1, 2, 3):
                if os.path.exists(f'{HERE}/runs/rhythm3_{kind}_m{mot}_{s}.pt'): arms[f'{kind}_m{mot}_{s}'] = Live(kind, mot, s)
    for arm, f in arms.items():
        row = {}
        for L in (0, 2):
            S.EAR_FILTER = f; sc = [S.run(b, th, 'listen', w, noise=float(L))['score'] for w in range(200_000, 200_100)]; S.EAR_FILTER = None
            row[f'L{L}'] = dict(score=float(np.mean(sc)), sem=float(np.std(sc) / 10))
        out[arm] = row; print(f"brain {bseed} {arm:12s} L0 {row['L0']['score']:5.1f}  L2 {row['L2']['score']:5.1f}", flush=True)
    json.dump(dict(soundc=S.SOUNDC, arms=out), open(f'{HERE}/results/rhythm3_test_{bseed}.json', 'w'), indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'data': record()
    elif a and a[0] == 'probe': probe()
    elif a and a[0] == 'test': test(int(a[1]))
    else: train()
