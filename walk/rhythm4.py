"""Pitch school: Doppler as a shift along a log-pitch axis, and a unit that links its own movement to it (owner: "And the pitch shift?" ...
"That's actually what I was interested in, because it will tie back with navigation and other aspects", LOG 2026-12-05).
The point is the cognitive lesson, not audio: on a log-pitch axis Doppler is a slide (approaching slides every source up, retreating down), so a
rule shared along that axis should be unaffected by it; and a unit that also feels its own speed can learn "my movement made this rise", which is
a gradient sense for navigation (rising = closing in).
  python rhythm4.py data              busy-world streams with pitch (skills.PITCH=1) and slow sound (SOUNDC 30 m/s): per ear, loudness in 12 pitch
                                      bands, the mate's part per band, own speed and turn rate   -> runs/rhythm4_data.npz
  KIND=sheet MOT=1 SEED=1 python rhythm4.py   train (KIND sheet | untied | gru)                  -> runs/rhythm4_<kind>_m<MOT>_<seed>.pt, results/...json
  python rhythm4.py probe             does the unit use its own motion to read a Doppler-shifted call?  -> results/rhythm4_probe.json
  python rhythm4.py test BRAIN        hearing brain with each lobe in this world                 -> results/rhythm4_test_<b>.json
Lobes (one per ear; gate per pitch band; the ear passes max over bands of gate x loudness; trained to pass exactly the mate's part per band):
  sheet   a 2-D sheet of cells, 12 pitch bands x 40 delays (0.8 s); EVERY cell runs the same rule on [loudness in its band now, in its band d steps ago,
          their product, the neighbouring bands d steps ago (so a sliding pitch can be followed), own speed, own turning]; leaky accumulators; the
          read-out over delays is shared by all bands; the only pitch-specific numbers are a preferred-pitch bias per band (12). ~166 numbers.
  untied  the same sheet, but every pitch band has its own rule and read-out (control: does sharing along pitch matter?). ~1,850 numbers.
  gru     a plain recurrent net, 32 units, on all bands + motion; a gate per band. ~4,700 numbers.
MOT 1: own speed / 5 and turn rate / 2 as inputs; MOT 0: held at 0."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ.setdefault('SOUNDC', '30'); os.environ.setdefault('PITCH', '1')
import skills as S
torch.set_num_threads(2)
E = os.environ.get
NB, LB, HID, D = len(S.BANDS), 40, 8, 2


class Sheet(nn.Module):
    def __init__(s, tied=True):
        super().__init__(); G = 1 if tied else NB; s.tied = tied
        s.W1 = nn.Parameter(torch.randn(G, 6, HID) * 0.5); s.b1 = nn.Parameter(torch.zeros(G, HID)); s.W2 = nn.Parameter(torch.randn(G, HID, D) * 0.3)
        s.lk = nn.Parameter(torch.tensor(1.0)); s.ro = nn.Parameter(torch.randn(G, LB, D) * 0.1); s.bb = nn.Parameter(torch.zeros(NB)); s.rb = nn.Parameter(torch.tensor(0.0))
    def init(s, B): return [torch.zeros(B, LB, NB), torch.zeros(B, NB, LB, D)]
    def step(s, x, m, st):   # x: B, NB; m: B, 2 -> gates B, NB
        hist, acc = st; B = x.shape[0]; hist = torch.cat([x[:, None, :], hist[:, :-1]], 1)            # B, LB, NB (age, band)
        past = hist.transpose(1, 2); now = x[:, :, None].expand(B, NB, LB)                             # B, NB, LB
        nb = torch.cat([past[:, 1:2] * 0, past[:, :-1]], 1) + torch.cat([past[:, 1:], past[:, :1] * 0], 1)   # neighbouring bands, same age
        mv = m[:, None, None, :].expand(B, NB, LB, 2)
        f = torch.cat([torch.stack([now, past, now * past, nb], 3), mv], 3)                            # B, NB, LB, 6
        if s.tied: c = torch.tanh(f @ s.W1[0] + s.b1[0]) @ s.W2[0]
        else: c = torch.einsum('bnlh,nhd->bnld', torch.tanh(torch.einsum('bnlf,nfh->bnlh', f, s.W1) + s.b1[None, :, None, :]), s.W2)
        lam = torch.sigmoid(s.lk); acc = lam * acc + (1 - lam) * c
        ro = s.ro[0][None, None] if s.tied else s.ro[None]
        return torch.sigmoid((acc * ro).sum((2, 3)) + s.bb + s.rb), [hist, acc]


class GRUB(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRUCell(NB + 2, 32); s.o = nn.Linear(32, NB)
    def init(s, B): return [torch.zeros(B, 32)]
    def step(s, x, m, st): h = s.g(torch.cat([x, m], 1), st[0]); return torch.sigmoid(s.o(h)), [h]


def make(kind): return Sheet(True) if kind == 'sheet' else Sheet(False) if kind == 'untied' else GRUB()


def run_seq(m, X, M):   # X: B, T, NB; M: B, T, 2 -> gates B, T, NB
    st = m.init(X.shape[0]); out = []
    for t in range(X.shape[1]): g, st = m.step(X[:, t], M[:, t], st); out.append(g)
    return torch.stack(out, 1)


def record(episodes=1000, seed0=950_000):
    rng = np.random.default_rng(4); brains = [(S.Brain(int(z['H'])), z['theta']) for z in (np.load(f'{HERE}/runs/skill_listen_{s}_cur.npz') for s in (1, 2, 3))]; X, Y, M = [], [], []
    for e in range(episodes):
        rec = []
        S.EAR_FILTER = lambda w, a: (rec.append((w['ear_bands'].copy(), w['ear_bands_mate'].copy(), w['self_v'] / 5.0, w['self_w'] / 2.0)), a)[-1]
        L = float(rng.uniform(0, 3)); k = e % 4; b, th = brains[k % 3]
        S.run(b, th, 'listen', seed0 + e, noise=L, **(dict(policy='straight') if k == 3 else {})); S.EAR_FILTER = None
        xb = np.array([q[0] for q in rec]); yb = np.array([q[1] for q in rec]); mv = np.array([[q[2], q[3]] for q in rec]); n = len(rec)
        if n < 300: xb, yb, mv = np.pad(xb, ((0, 300 - n), (0, 0), (0, 0))), np.pad(yb, ((0, 300 - n), (0, 0), (0, 0))), np.pad(mv, ((0, 300 - n), (0, 0)))
        for ear in (0, 1): X.append(xb[:, ear]); Y.append(yb[:, ear]); M.append(mv)
        if e % 250 == 0: print(f'recorded {e} episodes', flush=True)
    X, Y, M = (np.array(v, np.float32) for v in (X, Y, M)); np.savez_compressed(f'{HERE}/runs/rhythm4_data.npz', X=X, Y=Y, M=M)
    print('streams', X.shape, 'sound', S.SOUNDC, 'pitch bands', NB, flush=True)


def data():
    z = np.load(f'{HERE}/runs/rhythm4_data.npz'); X, Y, M = (torch.tensor(z[k]) for k in ('X', 'Y', 'M')); te = torch.arange(len(X)) % 10 == 0
    return X[~te], Y[~te], M[~te], X[te], Y[te], M[te]


def separation(g, X, Y):   # per band and step: gate where the band is the mate's alone, minus where only others sound
    mate = (Y > 0.05) & ((X - Y).abs() < 1e-6); dec = (X > 0.05) & (Y < 1e-6); return float(g[mate].mean() - g[dec].mean())


def evaluate(m, X, Y, M, mot):
    Mi = M if mot else torch.zeros_like(M)
    with torch.no_grad():
        g = run_seq(m, X, Mi); out = dict(mse=float(((g * X - Y) ** 2).mean()), mse_none=float(((X - Y) ** 2).mean()), sep=separation(g, X, Y))
        gen = torch.Generator().manual_seed(0); P = torch.stack([torch.randperm(X.shape[1], generator=gen) for _ in range(len(X))])
        idx = P[:, :, None].expand(-1, -1, NB); Xs, Ys = torch.gather(X, 1, idx), torch.gather(Y, 1, idx); Ms = torch.gather(Mi, 1, P[:, :, None].expand(-1, -1, 2))
        out['sep_time_shuffled'] = separation(run_seq(m, Xs, Ms), Xs, Ys)
        if mot:
            out['sep_motion_zeroed'] = separation(run_seq(m, X, torch.zeros_like(M)), X, Y)
            rp = torch.randperm(len(M), generator=gen); out['sep_motion_from_other_stream'] = separation(run_seq(m, X, M[rp]), X, Y)
    return out


def train():
    kind, mot, seed, steps = E('KIND', 'sheet'), int(E('MOT', '1')), int(E('SEED', '1')), int(E('STEPS', '1200')); name = f'rhythm4_{kind}_m{mot}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    Xtr, Ytr, Mtr, Xte, Yte, Mte = data(); torch.manual_seed(seed); m = make(kind); n = sum(p.numel() for p in m.parameters())
    opt = torch.optim.Adam(m.parameters(), lr=3e-3 if kind == 'gru' else 1e-2); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, mot=mot, seed=seed, steps=steps, nparams=n, soundc=S.SOUNDC)), flush=True)
    for it in range(steps + 1):
        if it % 200 == 0:
            with torch.no_grad(): g = run_seq(m, Xte[:200], Mte[:200] if mot else torch.zeros_like(Mte[:200]))
            ev = dict(step=it, mse=float(((g * Xte[:200] - Yte[:200]) ** 2).mean()), sep=separation(g, Xte[:200], Yte[:200])); hist.append(ev)
            print(f"step {it:5d}  mse {ev['mse']:.5f}  separation {ev['sep']:+.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        i = torch.randint(0, len(Xtr), (32,)); Mi = Mtr[i] if mot else torch.zeros_like(Mtr[i]); loss = ((run_seq(m, Xtr[i], Mi) * Xtr[i] - Ytr[i]) ** 2).mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind, mot=mot), f'{HERE}/runs/{name}.pt'); ev = evaluate(m, Xte, Yte, Mte, mot)
    json.dump(dict(config=dict(kind=kind, mot=mot, seed=seed, steps=steps, nparams=n, soundc=S.SOUNDC), history=hist, test=ev, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: " + '  '.join(f'{k} {v:+.4f}' for k, v in ev.items()), flush=True)


def load(kind, mot, seed):
    m = make(kind); m.load_state_dict(torch.load(f'{HERE}/runs/rhythm4_{kind}_m{mot}_{seed}.pt', weights_only=False)['state']); m.eval(); return m


def probe():
    """The same sound, heard while approaching (it is the mate, Doppler-raised) and while standing still (it is a decoy at that pitch and rhythm).
    A source ahead at 20 m; approaching at 4 m/s in 30 m/s sound raises the mate's pitch by log2(1 + 4/30) = +0.18 octave and shortens its rhythm to
    0.6 / 1.133 = 0.53 s. Gate on the source's band, last 3 s. Also the retreating case (-0.21 octave, 0.69 s). A unit that links its own motion to
    the shift passes the sound when its motion explains it and blocks it when it does not: 'approach' gate > 'still' gate."""
    T = 300; t = np.arange(T) * S.DT; out = {}
    def stream(shift, per):
        on = ((t + 0.1) % per) < 0.15; return torch.tensor(np.outer(on * 0.5, np.exp(-0.5 * ((S.BANDS - shift) / S.BANDW) ** 2))[None], dtype=torch.float32)
    cases = dict(approach=(np.log2(1 + 4 / 30), 0.6 / (1 + 4 / 30), 4.0), retreat=(np.log2(1 - 4 / 30), 0.6 / (1 - 4 / 30), -4.0), unshifted=(0.0, 0.6, 0.0))
    for kind in ('sheet', 'untied', 'gru'):
        for mot in (1, 0):
            for seed in (1, 2, 3):
                if not os.path.exists(f'{HERE}/runs/rhythm4_{kind}_m{mot}_{seed}.pt'): continue
                m = load(kind, mot, seed); row = {}
                for name, (sh, per, v) in cases.items():
                    X = stream(sh, per); band = int(np.argmin(np.abs(S.BANDS - sh)))
                    for vv, lab in ((v, 'moving_as_physics_says'), (0.0, 'standing_still')):
                        M = torch.zeros(1, T, 2); M[:, :, 0] = vv / 5.0 * mot
                        with torch.no_grad(): row[f'{name}_{lab}'] = float(run_seq(m, X, M)[0, 150:, band].mean())
                row['approach_effect'] = row['approach_moving_as_physics_says'] - row['approach_standing_still']; row['retreat_effect'] = row['retreat_moving_as_physics_says'] - row['retreat_standing_still']
                out[f'{kind}_m{mot}_{seed}'] = row
                print(f"{kind} m{mot} {seed}: raised call: gate approaching {row['approach_moving_as_physics_says']:.2f} vs standing {row['approach_standing_still']:.2f};  lowered call: retreating {row['retreat_moving_as_physics_says']:.2f} vs standing {row['retreat_standing_still']:.2f};  unshifted call standing {row['unshifted_standing_still']:.2f}", flush=True)
    json.dump(out, open(f'{HERE}/results/rhythm4_probe.json', 'w'), indent=1)


class Live:
    def __init__(s, kind, mot, seed): s.m, s.mot, s.st = load(kind, mot, seed), mot, None
    def __call__(s, w, a):
        if w['n'] == 1 or s.st is None: s.st = s.m.init(2)
        x = torch.tensor(w['ear_bands'], dtype=torch.float32); mv = torch.tensor([[w['self_v'] / 5.0, w['self_w'] / 2.0]] * 2, dtype=torch.float32) * s.mot
        with torch.no_grad(): g, s.st = s.m.step(x, mv, s.st)
        return (g.numpy() * w['ear_bands']).max(1)


def test(bseed):
    z = np.load(f'{HERE}/runs/skill_listen_{bseed}_cur.npz'); b, th = S.Brain(int(z['H'])), z['theta']; out = {}
    arms = dict(none=None, oracle=lambda w, a: w['ear_bands_mate'].max(1), bands_max=lambda w, a: w['ear_bands'].max(1))
    for kind in ('sheet', 'untied', 'gru'):
        for mot in (1, 0):
            for s in (1, 2, 3):
                if os.path.exists(f'{HERE}/runs/rhythm4_{kind}_m{mot}_{s}.pt'): arms[f'{kind}_m{mot}_{s}'] = Live(kind, mot, s)
    for arm, f in arms.items():
        row = {}
        for L in (0, 2):
            S.EAR_FILTER = f; sc = [S.run(b, th, 'listen', w, noise=float(L))['score'] for w in range(200_000, 200_100)]; S.EAR_FILTER = None
            row[f'L{L}'] = dict(score=float(np.mean(sc)), sem=float(np.std(sc) / 10))
        out[arm] = row; print(f"brain {bseed} {arm:12s} L0 {row['L0']['score']:5.1f}  L2 {row['L2']['score']:5.1f}", flush=True)
    json.dump(dict(soundc=S.SOUNDC, arms=out), open(f'{HERE}/results/rhythm4_test_{bseed}.json', 'w'), indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'data': record()
    elif a and a[0] == 'probe': probe()
    elif a and a[0] == 'test': test(int(a[1]))
    else: train()
