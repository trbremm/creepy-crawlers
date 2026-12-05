"""Rhythm school: a memory lobe that lets the hearing brain pick its mate out of other chirpers by rhythm
(owner: "Yes" to the rhythm school with a tape lobe, LOG 2026-12-05; REVIEW 2026-12-05 05:25 tape volume; LOG 2026-12-04 11:00:
busy-world hearing is not rescued by training, and the hearing brain has no memory, while only the rhythm tells the mate apart).
  python rhythm.py data                record raw ear streams in busy worlds -> runs/rhythm_data.npz
  KIND=tape SEED=1 python rhythm.py    train one lobe (KIND: tape | gru)  -> runs/rhythm_<kind>_<seed>.pt, results/rhythm_<kind>_<seed>.json
  python rhythm.py test <brain seed>   the hearing brains with each lobe in front, busy world  -> results/rhythm_test_<brain seed>.json
The school (isolated): one lobe per ear (the same lobe on both ears) sees only that ear's raw loudness each step (all chirps, max-combined,
plus wind clicks: what the ear gets before its fading trace) and gives a gate g in (0, 1); the ear passes g x loudness on. It is trained
(gradient, MSE) to pass exactly the mate's part: target = the mate's own loudness at that ear (known in the simulation). The mate chirps
every 0.6 s; other chirpers every 0.45-0.8 s (some by chance close to 0.6 s: those cannot be told apart by rhythm at all).
Lobes:
  tape  64 cells along a delay line (cell i holds the loudness of i steps ago, 0.02 s per step: 1.28 s, two mate periods). Every cell runs
        the SAME rule (8 tanh units -> 2) on [now, i steps ago, now x i steps ago], with a leaky accumulator (learned leak); the gate reads
        all cells (2 x 64 read-out numbers: which delays matter is learned there). 178 numbers.
  gru   a plain recurrent net, 16 units, on the loudness now. 929 numbers.
Controls in the test: none (raw ears, the brain as it is) and oracle (the ears hear only the mate: the ceiling).
Transplant test: hearing brains skill_listen_<s>_cur (trained in a quiet world, unchanged), dot body, 100 worlds per busy level 0/1/2/4."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import skills as S
torch.set_num_threads(2)
E = os.environ.get
LB, HID, D = 64, 8, 2


def record(episodes=1500, seed0=700_000):
    """Raw ear loudness and the mate's part, per ear and step, from the three hearing brains and a wandering policy in busy worlds (L ~ U(0, 3))."""
    X, Y = [], []
    rng = np.random.default_rng(1)
    brains = [(S.Brain(int(z['H'])), z['theta']) for z in (np.load(f'{HERE}/runs/skill_listen_{s}_cur.npz') for s in (1, 2, 3))]
    for e in range(episodes):
        raw, mate = [], []
        S.EAR_FILTER = lambda w, a: (raw.append(w['ear_raw'].copy()), mate.append(w['ear_mate'].copy()), a)[-1]
        L = float(rng.uniform(0, 3)); k = e % 4
        if k < 3: b, th = brains[k]; S.run(b, th, 'listen', seed0 + e, noise=L)
        else: S.run(brains[0][0], brains[0][1], 'listen', seed0 + e, noise=L, policy='straight')
        S.EAR_FILTER = None
        r, m = np.array(raw), np.array(mate)
        if len(r) < 300: r, m = np.pad(r, ((0, 300 - len(r)), (0, 0))), np.pad(m, ((0, 300 - len(m)), (0, 0)))
        X += [r[:, 0], r[:, 1]]; Y += [m[:, 0], m[:, 1]]
        if e % 300 == 0: print(f'recorded {e} episodes', flush=True)
    X, Y = np.array(X, np.float32), np.array(Y, np.float32); np.savez(f'{HERE}/runs/rhythm_data.npz', X=X, Y=Y)
    print('streams', X.shape, 'share of loud steps where the mate is the loudness:', float(((Y > 0.05) & (np.abs(X - Y) < 1e-6)).sum() / max((X > 0.05).sum(), 1)))


class Tape(nn.Module):
    def __init__(s):
        super().__init__(); s.W1 = nn.Parameter(torch.randn(3, HID) * 0.5); s.b1 = nn.Parameter(torch.zeros(HID)); s.W2 = nn.Parameter(torch.randn(HID, D) * 0.3)
        s.lk = nn.Parameter(torch.tensor(1.0)); s.ro = nn.Parameter(torch.randn(LB, D) * 0.1); s.rb = nn.Parameter(torch.tensor(0.0))

    def forward(s, x):   # x: B, T -> gates B, T
        B, T = x.shape; hist = torch.zeros(B, LB); acc = torch.zeros(B, LB, D); lam = torch.sigmoid(s.lk); out = []
        for t in range(T):
            hist = torch.cat([x[:, t:t + 1], hist[:, :-1]], 1); now = x[:, t:t + 1].expand(B, LB)
            f = torch.stack([now, hist, now * hist], 2); c = torch.tanh(f @ s.W1 + s.b1) @ s.W2; acc = lam * acc + (1 - lam) * c
            out.append(torch.sigmoid((acc * s.ro).sum((1, 2)) + s.rb))
        return torch.stack(out, 1)


class GRU(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRU(1, 16, batch_first=True); s.o = nn.Linear(16, 1)
    def forward(s, x): return torch.sigmoid(s.o(s.g(x[:, :, None])[0]))[:, :, 0]


def make(kind): return Tape() if kind == 'tape' else GRU()


def train():
    kind, seed, steps = E('KIND', 'tape'), int(E('SEED', '1')), int(E('STEPS', '1500')); name = f'rhythm_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    z = np.load(f'{HERE}/runs/rhythm_data.npz'); X, Y = torch.tensor(z['X']), torch.tensor(z['Y']); n = len(X); te = torch.arange(n) % 10 == 0   # every 10th stream held out
    torch.manual_seed(seed); m = make(kind); opt = torch.optim.Adam(m.parameters(), lr=1e-2 if kind == 'tape' else 3e-3); Xtr, Ytr = X[~te], Y[~te]; t0 = time.time(); hist = []
    nparams = sum(p.numel() for p in m.parameters()); print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=nparams, streams=n)), flush=True)
    for it in range(steps + 1):
        if it % 250 == 0:
            with torch.no_grad(): ev = evaluate(m, X[te], Y[te]); hist.append(dict(step=it, **ev)); print(f"step {it:5d}  mse {ev['mse']:.4f} (pass-all {ev['mse_none']:.4f})  gate on mate-only steps {ev['gate_mate']:.2f}  on decoy-only steps {ev['gate_decoy']:.2f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        i = torch.randint(0, len(Xtr), (64,)); g = m(Xtr[i]); loss = ((g * Xtr[i] - Ytr[i]) ** 2).mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=nparams), history=hist, test=hist[-1], seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: mse {hist[-1]['mse']:.4f} (pass-all {hist[-1]['mse_none']:.4f}); gate on mate-only steps {hist[-1]['gate_mate']:.2f}, decoy-only {hist[-1]['gate_decoy']:.2f}; {nparams} numbers", flush=True)


def evaluate(m, X, Y):
    g = m(X); mse = float(((g * X - Y) ** 2).mean()); none = float(((X - Y) ** 2).mean())
    mate_only = (Y > 0.05) & ((X - Y).abs() < 1e-6); decoy_only = (X > 0.05) & (Y < 1e-6)
    return dict(mse=mse, mse_none=none, gate_mate=float(g[mate_only].mean()), gate_decoy=float(g[decoy_only].mean()))


class Live:
    """The trained lobe stepped one sample at a time (numpy), one state per ear, for use inside skills.run."""
    def __init__(s, path):
        z = torch.load(path, weights_only=False); s.kind = z['kind']; st = {k: v.numpy() for k, v in z['state'].items()}; s.p = st; s.reset()

    def reset(s): s.hist = np.zeros((2, LB)); s.acc = np.zeros((2, LB, D)); s.h = np.zeros((2, 16))

    def __call__(s, w, a):
        if w['n'] == 1: s.reset()
        p, g = s.p, np.zeros(2)
        for e in range(2):
            x = float(a[e])
            if s.kind == 'tape':
                s.hist[e] = np.concatenate([[x], s.hist[e, :-1]]); f = np.stack([np.full(LB, x), s.hist[e], x * s.hist[e]], 1); c = np.tanh(f @ p['W1'] + p['b1']) @ p['W2']
                lam = 1 / (1 + np.exp(-p['lk'])); s.acc[e] = lam * s.acc[e] + (1 - lam) * c; g[e] = 1 / (1 + np.exp(-((s.acc[e] * p['ro']).sum() + p['rb'])))
            else:
                Wi, Wh, bi, bh = p['g.weight_ih_l0'], p['g.weight_hh_l0'], p['g.bias_ih_l0'], p['g.bias_hh_l0']; gi = Wi[:, 0] * x + bi; gh = Wh @ s.h[e] + bh
                r = 1 / (1 + np.exp(-(gi[:16] + gh[:16]))); zz = 1 / (1 + np.exp(-(gi[16:32] + gh[16:32]))); nn_ = np.tanh(gi[32:] + r * gh[32:]); s.h[e] = (1 - zz) * nn_ + zz * s.h[e]
                g[e] = 1 / (1 + np.exp(-(p['o.weight'][0] @ s.h[e] + p['o.bias'][0])))
        return g * a


def test(bseed):
    out = {}; z = np.load(f'{HERE}/runs/skill_listen_{bseed}_cur.npz'); b, th = S.Brain(int(z['H'])), z['theta']
    arms = dict(none=None, oracle=lambda w, a: w['ear_mate'])
    for kind in ('tape', 'gru'):
        for s in (1, 2, 3):
            if os.path.exists(f'{HERE}/runs/rhythm_{kind}_{s}.pt'): arms[f'{kind}_{s}'] = Live(f'{HERE}/runs/rhythm_{kind}_{s}.pt')
    for arm, f in arms.items():
        row = {}
        for L in (0, 1, 2, 4):
            S.EAR_FILTER = f; sc = [S.run(b, th, 'listen', w, noise=float(L))['score'] for w in range(200_000, 200_100)]; S.EAR_FILTER = None
            row[f'L{L}'] = dict(score=float(np.mean(sc)), sem=float(np.std(sc) / 10))
        out[arm] = row; print(f'brain {bseed} {arm:8s} ' + '  '.join(f"L{L}: {row[f'L{L}']['score']:5.1f}" for L in (0, 1, 2, 4)), flush=True)
    json.dump(out, open(f'{HERE}/results/rhythm_test_{bseed}' + (f'_c{S.SOUNDC:g}' if S.SOUNDC else '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'data': record()
    elif len(sys.argv) > 1 and sys.argv[1] == 'test': test(int(sys.argv[2]))
    else: train()
