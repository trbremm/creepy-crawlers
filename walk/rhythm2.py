"""Rhythm school, part 2: does the ORIENTATION of a volume matter? (owner: "I wonder if volume orientation matter, if we need a mix (inspired
by the inner ear)" -> "Yes", LOG 2026-12-05 05:21). Builds on rhythm.py (same school, data, gate, hook); rhythm.py itself is unchanged.
  python rhythm2.py data075             record the same busy-world ear streams with the mate chirping every 0.75 s -> runs/rhythm_data_p0.75.npz
  KIND=coch SEED=1 python rhythm2.py    train a lobe on the 0.6 s data (KIND: coch | mix)        -> runs/rhythm_<kind>_<seed>.pt
  python rhythm2.py transfer KIND SEED  "a different species": retrain ONLY the read-out on 0.75 s data, 300 steps (and, for reference, the whole
                                        lobe from scratch for 300 steps)                          -> results/rhythm_transfer_<kind>_<seed>.json
  python rhythm2.py test BRAINSEED      the hearing brain with the coch / mix lobes in front       -> results/rhythm_test2_<brain seed>.json
Lobes (the tape and gru lobes are in rhythm.py):
  coch  a cochlea-like bank: 24 places, each a damped resonator with its own natural period, spread evenly on a log scale from 0.3 to 1.2 s
        (place = period, like the cochlea's place = pitch). Each resonator is driven by the ear's loudness; its decay time is one learned
        number. Every place runs the SAME learned cell on [loudness now, the resonator's predicted swing now (2 numbers), its size,
        loudness x swing]; a read-out over places (24 x 2) gives the gate. The tape is laid along TIME (delay), the bank along FREQUENCY.
  mix   a tape (as rhythm.py) and a bank side by side, their read-outs summed into one gate, like the inner ear's canals covering each
        other's blind axes.
The transfer test is where orientation should show: moving the mate from 0.6 to 0.75 s moves the useful place along the bank (and the useful
delay along the tape) but leaves the shared cell rule as it is, so a read-out-only retrain should be enough there; a plain GRU has no such axis."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import skills as S, rhythm as R
torch.set_num_threads(2)
E = os.environ.get
NPL, HC, D, K = 24, 8, 2, 5.0
PER = np.exp(np.linspace(np.log(0.3), np.log(1.2), NPL)); OM = 2 * np.pi / PER; CR, SR = np.cos(OM * S.DT), np.sin(OM * S.DT)


class Coch(nn.Module):
    def __init__(s):
        super().__init__(); s.W1c = nn.Parameter(torch.randn(5, HC) * 0.5); s.b1c = nn.Parameter(torch.zeros(HC)); s.W2c = nn.Parameter(torch.randn(HC, D) * 0.3)
        s.lt = nn.Parameter(torch.tensor(0.0)); s.roc = nn.Parameter(torch.randn(NPL, D) * 0.1); s.rb = nn.Parameter(torch.tensor(0.0))
        s.register_buffer('cr', torch.tensor(CR, dtype=torch.float32)); s.register_buffer('sr', torch.tensor(SR, dtype=torch.float32))

    def logits(s, x):
        B, T = x.shape; re = torch.zeros(B, NPL); im = torch.zeros(B, NPL); dec = torch.exp(-S.DT / torch.exp(s.lt)); out = []
        for t in range(T):
            xt = x[:, t:t + 1]; re2 = dec * (re * s.cr - im * s.sr); im2 = dec * (re * s.sr + im * s.cr); mag = torch.sqrt(re2 ** 2 + im2 ** 2 + 1e-6)
            f = torch.stack([xt.expand(B, NPL), K * re2, K * im2, K * mag, xt * K * re2], 2); c = torch.tanh(f @ s.W1c + s.b1c) @ s.W2c
            out.append((c * s.roc).sum((1, 2))); re = re2 + (1 - dec) * xt; im = im2
        return torch.stack(out, 1)

    def forward(s, x): return torch.sigmoid(s.logits(x) + s.rb)


class TapeL(nn.Module):   # rhythm.py's tape, giving its read-out sum (for the mix)
    def __init__(s):
        super().__init__(); s.W1 = nn.Parameter(torch.randn(3, R.HID) * 0.5); s.b1 = nn.Parameter(torch.zeros(R.HID)); s.W2 = nn.Parameter(torch.randn(R.HID, D) * 0.3)
        s.lk = nn.Parameter(torch.tensor(1.0)); s.ro = nn.Parameter(torch.randn(R.LB, D) * 0.1)

    def logits(s, x):
        B, T = x.shape; hist = torch.zeros(B, R.LB); acc = torch.zeros(B, R.LB, D); lam = torch.sigmoid(s.lk); out = []
        for t in range(T):
            hist = torch.cat([x[:, t:t + 1], hist[:, :-1]], 1); now = x[:, t:t + 1].expand(B, R.LB)
            c = torch.tanh(torch.stack([now, hist, now * hist], 2) @ s.W1 + s.b1) @ s.W2; acc = lam * acc + (1 - lam) * c; out.append((acc * s.ro).sum((1, 2)))
        return torch.stack(out, 1)


class Mix(nn.Module):
    def __init__(s): super().__init__(); s.t = TapeL(); s.c = Coch()
    def forward(s, x): return torch.sigmoid(s.t.logits(x) + s.c.logits(x) + s.c.rb)


def make(kind):
    if kind == 'coch': return Coch()
    if kind == 'mix': return Mix()
    return R.make(kind)


READOUT = dict(tape=('ro', 'rb'), coch=('roc', 'rb'), mix=('t.ro', 'c.roc', 'c.rb'), gru=('o.weight', 'o.bias'))


def load(kind, seed):
    m = make(kind); m.load_state_dict(torch.load(f'{HERE}/runs/rhythm_{kind}_{seed}.pt', weights_only=False)['state']); return m


def data(path):
    z = np.load(path); X, Y = torch.tensor(z['X']), torch.tensor(z['Y']); te = torch.arange(len(X)) % 10 == 0; return X[~te], Y[~te], X[te], Y[te]


def fit(m, params, Xtr, Ytr, Xte, Yte, steps, lr, every, t0, tag):
    opt = torch.optim.Adam(params, lr=lr); hist = []
    for it in range(steps + 1):
        if it % every == 0 or it in (25, 50):
            with torch.no_grad(): ev = R.evaluate(m, Xte, Yte)
            hist.append(dict(step=it, **ev)); print(f"{tag} step {it:5d}  mse {ev['mse']:.4f} (pass-all {ev['mse_none']:.4f})  gate mate {ev['gate_mate']:.2f} decoy {ev['gate_decoy']:.2f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        i = torch.randint(0, len(Xtr), (64,)); loss = ((m(Xtr[i]) * Xtr[i] - Ytr[i]) ** 2).mean(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(params, 1.0); opt.step()
    return hist


def train():
    kind, seed, steps = E('KIND', 'coch'), int(E('SEED', '1')), int(E('STEPS', '1500')); name = f'rhythm_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    Xtr, Ytr, Xte, Yte = data(f'{HERE}/runs/rhythm_data.npz'); torch.manual_seed(seed); m = make(kind); n = sum(p.numel() for p in m.parameters()); t0 = time.time()
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n)), flush=True)
    hist = fit(m, list(m.parameters()), Xtr, Ytr, Xte, Yte, steps, 1e-2, 250, t0, name)
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n), history=hist, test=hist[-1], seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: mse {hist[-1]['mse']:.4f} (pass-all {hist[-1]['mse_none']:.4f}); gate on mate-only steps {hist[-1]['gate_mate']:.2f}, decoy-only {hist[-1]['gate_decoy']:.2f}; {n} numbers", flush=True)


def transfer(kind, seed, steps=300):
    name = f'rhythm_transfer_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    Xtr, Ytr, Xte, Yte = data(f'{HERE}/runs/rhythm_data_p0.75.npz'); t0 = time.time(); torch.manual_seed(seed)
    m = load(kind, seed); named = dict(m.named_parameters()); ro = [named[k] for k in READOUT[kind]]
    for p in m.parameters(): p.requires_grad_(any(p is q for q in ro))
    readout = fit(m, ro, Xtr, Ytr, Xte, Yte, steps, 1e-2 if kind != 'gru' else 3e-3, 100, t0, f'{name} read-out only')
    torch.manual_seed(seed); m2 = make(kind); scratch = fit(m2, list(m2.parameters()), Xtr, Ytr, Xte, Yte, steps, 1e-2 if kind != 'gru' else 3e-3, 100, t0, f'{name} whole lobe from scratch')
    json.dump(dict(kind=kind, seed=seed, readout_only=readout, scratch=scratch, readout_numbers=sum(p.numel() for p in ro), seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: before {readout[0]['mse']:.4f}; read-out only after 50 / {steps} steps {readout[2]['mse']:.4f} / {readout[-1]['mse']:.4f}; whole lobe from scratch after {steps} {scratch[-1]['mse']:.4f}; pass-all {readout[0]['mse_none']:.4f}", flush=True)


class LiveX:
    """coch / mix stepped one sample at a time (numpy), one state per ear (tape and gru: rhythm.Live)."""
    def __init__(s, kind, seed):
        s.kind = kind; st = {k: v.numpy() for k, v in torch.load(f'{HERE}/runs/rhythm_{kind}_{seed}.pt', weights_only=False)['state'].items()}; s.p = st; s.reset()

    def reset(s): s.re = np.zeros((2, NPL)); s.im = np.zeros((2, NPL)); s.hist = np.zeros((2, R.LB)); s.acc = np.zeros((2, R.LB, D))

    def coch(s, e, x, p, pre=''):
        dec = np.exp(-S.DT / np.exp(p[pre + 'lt'])); re2 = dec * (s.re[e] * CR - s.im[e] * SR); im2 = dec * (s.re[e] * SR + s.im[e] * CR); mag = np.sqrt(re2 ** 2 + im2 ** 2 + 1e-6)
        f = np.stack([np.full(NPL, x), K * re2, K * im2, K * mag, x * K * re2], 1); c = np.tanh(f @ p[pre + 'W1c'] + p[pre + 'b1c']) @ p[pre + 'W2c']
        s.re[e], s.im[e] = re2 + (1 - dec) * x, im2; return float((c * p[pre + 'roc']).sum())

    def tape(s, e, x, p, pre):
        s.hist[e] = np.concatenate([[x], s.hist[e, :-1]]); c = np.tanh(np.stack([np.full(R.LB, x), s.hist[e], x * s.hist[e]], 1) @ p[pre + 'W1'] + p[pre + 'b1']) @ p[pre + 'W2']
        lam = 1 / (1 + np.exp(-p[pre + 'lk'])); s.acc[e] = lam * s.acc[e] + (1 - lam) * c; return float((s.acc[e] * p[pre + 'ro']).sum())

    def __call__(s, w, a):
        if w['n'] == 1: s.reset()
        g = np.zeros(2); p = s.p
        for e in range(2):
            x = float(a[e])
            z = s.coch(e, x, p) + p['rb'] if s.kind == 'coch' else s.tape(e, x, p, 't.') + s.coch(e, x, p, 'c.') + p['c.rb']
            g[e] = 1 / (1 + np.exp(-z))
        return g * a


def test(bseed, kinds=('coch', 'mix')):
    out = {}; z = np.load(f'{HERE}/runs/skill_listen_{bseed}_cur.npz'); b, th = S.Brain(int(z['H'])), z['theta']
    arms = dict(none=None, oracle=lambda w, a: w['ear_mate'])
    for kind in kinds:
        for s in (1, 2, 3):
            if os.path.exists(f'{HERE}/runs/rhythm_{kind}_{s}.pt'): arms[f'{kind}_{s}'] = LiveX(kind, s)
    for arm, f in arms.items():
        row = {}
        for L in (0, 1, 2, 4):
            S.EAR_FILTER = f; sc = [S.run(b, th, 'listen', w, noise=float(L))['score'] for w in range(200_000, 200_100)]; S.EAR_FILTER = None
            row[f'L{L}'] = dict(score=float(np.mean(sc)), sem=float(np.std(sc) / 10))
        out[arm] = row; print(f'brain {bseed} {arm:8s} ' + '  '.join(f"L{L}: {row[f'L{L}']['score']:5.1f}" for L in (0, 1, 2, 4)), flush=True)
    json.dump(out, open(f'{HERE}/results/rhythm_test2_{bseed}' + (f'_c{S.SOUNDC:g}' if S.SOUNDC else '') + '.json', 'w'), indent=1)


def data075(episodes=1500):
    S.MATEP = 0.75; p = f'{HERE}/runs/rhythm_data.npz'; keep = f'{HERE}/runs/rhythm_data_keep.npz'
    os.replace(p, keep)                        # rhythm.record writes to rhythm_data.npz: move the 0.6 s data aside, record, then swap back
    try: R.record(episodes=episodes, seed0=800_000); os.replace(p, f'{HERE}/runs/rhythm_data_p0.75.npz')
    finally: os.replace(keep, p)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'data075': data075()
    elif a and a[0] == 'transfer': transfer(a[1], int(a[2]))
    elif a and a[0] == 'test': test(int(a[1]))
    else: train()
