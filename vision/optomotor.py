"""Optomotor board with an efference copy (vision/PLAN_flyvision.md rung 4; von Holst & Mittelstaedt's test, 1950).

A bug in a drum (vision/drum.py, frozen shelf eye). Every tick it has a voluntary command c (what it wants to do: turn toward something,
or nothing) and adds a steadying reflex built from the two frozen cells of vision/efference.py:
    COPY arm:   r = f - F(u)          the flow the world caused (own turn predicted and removed)
                u = c + K * G(-r)     turn so as to see the opposite of the world's flow (cancel it)
    RAW arm:    r = f                 no efference copy: every flow is treated as the world's
    NONE arm:   u = c                 no reflex
    FIR arm:    r = f - FIR(u)        the hand scaffold copy (16-tap linear filter) in place of F, G kept
    MIRROR:     the eye is mounted mirrored (f -> -f; the fly with its head turned upside down)
Episodes (T = 300 ticks): drum turns by itself at a held speed (steps, up to 0.25 ommatidia per tick) in [0, 150), still after;
voluntary turns c in [150, 300) (held commands +-0.5 for 20-40 ticks, pauses between), none before.
Scores: slip (mean |v| while the drum turns and c = 0, lower = steadier), voluntary gain (own heading change / heading change the same
commands give with no reflex, on still-drum ticks), and spin (mean |w| with the mirrored eye, c = 0).
  FSEED=1 GSEED=1 python -B vision/optomotor.py   -> results/optomotor_f<f>_g<g>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import efference as EF, drum as DR, density as DN
FSEED, GSEED = int(os.environ.get('FSEED', '1')), int(os.environ.get('GSEED', '1')); K = float(os.environ.get('K', '1.0'))
T, B = 300, 48


def episodes(rng):
    d = np.zeros((B, T), np.float32); c = np.zeros((B, T), np.float32)
    for b in range(B):
        t = 0
        while t < 150: h = int(rng.integers(30, 60)); d[b, t:min(t + h, 150)] = rng.uniform(-0.25, 0.25); t += h
        t = 150
        while t < T:
            h = int(rng.integers(20, 41)); c[b, t:t + h] = rng.choice([-0.5, 0.5]); t += h + int(rng.integers(10, 30))
    return d, c[:, :T]


class Stepper:
    """one cell on a DenseStrip, stepped tick by tick: x [B] -> out [B]"""
    def __init__(self, p, m, rng):
        self.st = DN.DenseStrip([None if s == 'F' else p for s in EF.LAY], m, True, rng); self.h = self.st.zeros(B)

    def __call__(self, x):
        fld = torch.stack([EF.UIN * torch.as_tensor(x, dtype=torch.float32), torch.zeros(B)], 1)[:, None]
        self.h, ar = self.st.step(self.h, EF.PT.turn(fld, 'half') if EF.HALF else fld); return ar[:, EF.OUT, 0]   # the same half-turn join as the schools


@torch.no_grad()
def run(arm, mirror, pf, pg, fir, d, c, eye='s1', em=2.0, cm=2.0, seed=0):
    rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, eye, rng); F = Stepper(pf, cm, rng); G = Stepper(pg, cm, rng)
    u = np.zeros(B, np.float32); hist = []; V, W, U = [], [], []
    for t in range(T):
        f, v, w = D.step(u, d[:, t]); f = -f if mirror else f
        pred = F(u).numpy()
        hist.append(u.copy()); uh = torch.tensor(np.stack(hist[-len(fir):][::-1], 1))
        if arm == 'none': refl = np.zeros(B)
        else:
            if arm == 'copy': r = f - pred
            elif arm == 'fir': r = f - (uh @ fir[:uh.shape[1]]).numpy()
            else: r = f
            refl = torch.clamp(G(torch.tensor(-r, dtype=torch.float32)) / EF.UIN, -1, 1).numpy()
        u = np.clip(c[:, t] + K * refl, -1, 1).astype(np.float32); V.append(v); W.append(w); U.append(u)
    return np.stack(V, 1), np.stack(W, 1), np.stack(U, 1)


def scores(V, W, d, c, W0):
    drum = (np.arange(T)[None] >= 20) & (np.arange(T)[None] < 150) & (d != 0)
    vol = np.arange(T)[None] >= 150
    gain = float(np.abs(W[:, 150:].sum(1)).sum() / max(1e-9, np.abs(W0[:, 150:].sum(1)).sum()))
    track = float(np.corrcoef(W[:, 150:].flatten(), W0[:, 150:].flatten())[0, 1])
    return dict(slip=float(np.abs(V)[drum].mean()), drum_speed=float(np.abs(d)[drum].mean()), vol_gain=gain, vol_track=track,
                spin=float(np.abs(W[:, 20:150]).mean()))


def main():
    pf = torch.load(f'{HERE}/runs/eff_fwd_s{FSEED}.pt'); pg = torch.load(f'{HERE}/runs/eff_inv_s{GSEED}.pt')
    fir = torch.tensor(json.load(open(f'{HERE}/results/eff_fwd_s{FSEED}.json'))['fir'], dtype=torch.float32); res = {}; t0 = time.time()
    for eye, em in (('s1', 2.0), ('s1', 1.0), ('s1', 3.0), ('s5', 2.0)):
        rng = np.random.default_rng(4242 + int(em) + int(eye[1:])); d, c = episodes(rng)
        _, W0, _ = run('none', False, pf, pg, fir, np.zeros_like(d), c, eye, em, seed=11)
        for cm in ((0.5, 1.0, 2.0, 3.0) if (eye, em) == ('s1', 2.0) else (2.0,)):
            for arm in ('none', 'raw', 'copy', 'fir'):
                for mirror in (False, True):
                    if mirror and arm == 'none': continue
                    V, W, U = run(arm, mirror, pf, pg, fir, d, c, eye, em, cm, seed=12)
                    sc = scores(V, W, d, c, W0); key = f'eye{eye}_m{em:g}_cell{cm:g}_{arm}{"_mirror" if mirror else ""}'; res[key] = sc
                    print(key, {k: round(v, 3) for k, v in sc.items()}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump(dict(fseed=FSEED, gseed=GSEED, k=K, results=res), open(f'{HERE}/results/optomotor_f{FSEED}_g{GSEED}{os.environ.get("SUF", "")}.json', 'w'), indent=1)


if __name__ == '__main__' and not os.environ.get('EXPORT'):
    main()


@torch.no_grad()
def export(path, n=3):
    """traces for the toy (docs/flyvision/): one episode set, every arm, n drums; per tick the drum turn d, command c, own turn w, slide v,
    the eye's number f, the copy's prediction, and the 12 brightnesses the eye saw. The toy only replays these."""
    pf = torch.load(f'{HERE}/runs/eff_fwd_s{FSEED}.pt'); pg = torch.load(f'{HERE}/runs/eff_inv_s{GSEED}.pt')
    fir = torch.tensor(json.load(open(f'{HERE}/results/eff_fwd_s{FSEED}.json'))['fir'], dtype=torch.float32)
    global B
    B0 = B; B = n; rng = np.random.default_rng(77); d, c = episodes(rng); out = dict(fseed=FSEED, gseed=GSEED, T=T, arms={})
    for arm, mirror in (('none', False), ('raw', False), ('copy', False), ('copy', True)):
        D = DR.Drum(B, 12, 2.0, 's1', np.random.default_rng(5)); F = Stepper(pf, 2.0, np.random.default_rng(6)); G = Stepper(pg, 2.0, np.random.default_rng(7))
        u = np.zeros(B, np.float32); rec = {k: [] for k in ('w', 'v', 'f', 'pred', 'u', 'x')}
        orig = D.S.step
        def spy(x, st, _o=orig): rec['x'].append(x[..., 0].numpy().round(3).tolist()); return _o(x, st)
        D.S.step = spy
        for t in range(T):
            f, v, w = D.step(u, d[:, t]); f = -f if mirror else f; pred = F(u).numpy()
            r = f - pred if arm == 'copy' else f
            refl = np.zeros(B) if arm == 'none' else torch.clamp(G(torch.tensor(-r, dtype=torch.float32)) / EF.UIN, -1, 1).numpy()
            u = np.clip(c[:, t] + K * refl, -1, 1).astype(np.float32)
            for k, val in (('w', w), ('v', v), ('f', f), ('pred', pred), ('u', u)): rec[k].append(np.round(val, 4).tolist())
        out['arms'][arm + ('_mirror' if mirror else '')] = rec
    out['d'] = np.round(d, 4).tolist(); out['c'] = np.round(c, 4).tolist(); B = B0
    json.dump(out, open(path, 'w'))
    print('wrote', path)


if __name__ == '__main__' and os.environ.get('EXPORT'):
    export(os.environ['EXPORT'])
