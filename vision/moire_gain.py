"""A fuzzy moire memory nudges the reflex's gain (fly ladder rung 2c, second try; person 12-12 22:52: "Maybe it should be more fuzzy, like an
abstract imprecise memory just to nudge the signal tuning" / "Moire?").

The eye's motion report for the same turn varies +-70% with the texture (vision/gain_probe.py). vision/band_probe.py found that the still
image the eye already sees predicts it: beat the image against built-in gratings of k = 1..4 cycles per eye (a moire with the eye's own
lattice; |sum_i b_i e^(2 pi i k i/N)|^2 is the texture's power in band k, the same whether the texture moves or not) plus its contrast;
a linear map from those reads the loudness at corr 0.89 on held-out textures (spread 70% -> 31%).

MEMORY (a plain tensor, made_of 'tensor'; the gratings are a fixed geometric operation): a least-squares map from [1, band shares 1..4,
contrast] to the eye's relative loudness, fitted on TRAINING drums (rng 600+seed, eye densities 1/2/3x, 3 x 64 textures), never on test.
NUDGE: g <- g + (map(features of the last 10 ticks) - g) / TN, a slow, imprecise estimate (the memory dial); the copy's prediction is scaled
by g and the world's flow is read as (f - g F(u)) / g, then the hand leaky integrator (vision/steady.Hand). No probe, the bug does not move to learn.
Arms (gains tuned on dev episodes rng 31 per arm; fresh test episodes rng 5150+): plain hand reflex; moire-nudged hand reflex.
  FSEED=1 python -B vision/moire_gain.py   -> results/moire_gain_f<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import efference as EF, drum as DR, steady as ST
FSEED = int(os.environ.get('FSEED', '1')); T = ST.T; NB = 4


def features(img):
    """img [B, N] brightness -> [B, 6]: 1, band shares k = 1..4 (moire with built-in gratings), contrast"""
    img = img - img.mean(1, keepdims=True); N = img.shape[1]; x = np.arange(N)
    E = np.stack([np.abs((img * np.exp(2j * np.pi * k * x / N)).sum(1)) ** 2 for k in range(1, NB + 1)], 1); tot = E.sum(1, keepdims=True) + 1e-9
    return np.concatenate([np.ones((img.shape[0], 1)), E / tot, img.std(1, keepdims=True)], 1)


def measure(rng_seed, em, B=64, TT=55):
    """true relative loudness per drum (held turn +-0.2) and the band features of the same first textures at rest"""
    out = []
    for amp in (0.2, 0.0):
        rng = np.random.default_rng(rng_seed); D = DR.Drum(B, 12, em, 's1', rng); X = []; F = []
        orig = D.S.step
        def spy(x, st, _o=orig): X.append(x[..., 0].numpy().copy()); return _o(x, st)
        D.S.step = spy; d = np.full((B, TT), amp, np.float32); d[B // 2:] = -amp
        for t in range(TT): F.append(D.step(np.zeros(B, np.float32), d[:, t])[0])
        out.append((np.stack(F, 1), np.stack(X, 1), d))
    (F, _, d), (_, X, _) = out; gain = (F[:, 15:] * np.sign(d[:, :1])).mean(1)
    return features(X[:, 5:].mean(1)), gain


def fit_memory():
    A, y = [], []
    for em in (1.0, 2.0, 3.0):
        f, g = measure(600 + FSEED + int(10 * em), em); A.append(f); y.append(g / g.mean())
    A, y = np.concatenate(A), np.concatenate(y); w = np.linalg.lstsq(A, y, rcond=None)[0]
    print('memory fit corr (train)', round(float(np.corrcoef(A @ w, y)[0, 1]), 3), flush=True); return w


@torch.no_grad()
def board(pf, d, c, arm, w=None, a=1.5, tau=1.0, TN=20.0, eye='s1', em=2.0, cm=2.0, seed=12, mirror=False):
    B = d.shape[0]; rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, eye, rng); Fc = ST.Strip(pf, cm, rng, B); R = ST.Hand(a, tau, B)
    lastx = [None]; orig = D.S.step
    def spy(x, st, _o=orig): lastx[0] = x[..., 0].numpy(); return _o(x, st)
    D.S.step = spy; img = None; g = np.ones(B); u = np.zeros(B, np.float32); V, W, Gs = [], [], []
    for t in range(T):
        f, v, w_ = D.step(u, d[:, t]); f = -f if mirror else f; p = Fc(torch.tensor(u)).numpy()
        if arm == 'moire':
            img = lastx[0] if img is None else img + (lastx[0] - img) / 10.0      # what the eye has seen lately (blurred by motion: fuzzy)
            g = g + (np.clip(features(img) @ w, 0.3, 3.0) - g) / TN
        r = (f - g * p) / g
        refl = torch.clamp(R(torch.tensor(-r, dtype=torch.float32)) / EF.UIN, -1, 1).numpy()
        u = np.clip(c[:, t] + refl, -1, 1).astype(np.float32); V.append(v); W.append(w_); Gs.append(g.copy())
    return np.stack(V, 1), np.stack(W, 1), np.stack(Gs, 1)


def tune(pf, arm, w):
    rng = np.random.default_rng(31); d, c = ST.episodes(32, rng); _, W0, _ = board(pf, np.zeros_like(d), c, 'plain', a=0.0); grid = []
    for a in (1.0, 1.5, 2.0, 3.0):
        for tau in (1.0, 3.0, 10.0):
            for TN in ((5.0, 20.0, 60.0) if arm == 'moire' else (20.0,)):
                V, W, _ = board(pf, d, c, arm, w, a, tau, TN); s = ST.score(V, W, d, c, W0); s.update(a=a, tau=tau, TN=TN); grid.append(s)
    ok = [s for s in grid if 0.85 <= s['kept'] <= 1.2] or grid; return min(ok, key=lambda s: s['slip'])


def main():
    pf = torch.load(f'{HERE}/runs/eff_fwd_s{FSEED}.pt'); w = fit_memory(); out = dict(fseed=FSEED, memory=w.tolist(), arms={}); t0 = time.time()
    # held-out check of the memory on fresh textures
    fx, gx = measure(9900 + FSEED, 2.0); px = fx @ w; out['memory_test'] = dict(corr=float(np.corrcoef(px, gx / gx.mean())[0, 1]),
        spread_raw=float(gx.std() / gx.mean()), spread_left=float((gx / gx.mean() - px).std()))
    print('memory test', out['memory_test'], flush=True)
    for arm in ('plain', 'moire'):
        best = tune(pf, arm, w); kw = dict(a=best['a'], tau=best['tau'], TN=best['TN']); res = dict(tuned=kw, test={})
        for eye, em in (('s1', 2.0), ('s1', 1.0), ('s1', 3.0), ('s5', 2.0)):
            rng = np.random.default_rng(5150 + int(em) + int(eye[1:])); d, c = ST.episodes(48, rng)
            _, W0, _ = board(pf, np.zeros_like(d), c, 'plain', a=0.0, eye=eye, em=em)
            for cm in ((0.5, 1.0, 2.0, 3.0) if (eye, em) == ('s1', 2.0) else (2.0,)):
                V, W, Gs = board(pf, d, c, arm, w, eye=eye, em=em, cm=cm, **kw); s = ST.score(V, W, d, c, W0)
                z = np.zeros_like(d); s['wobble'] = float(np.abs(board(pf, z, z, arm, w, eye=eye, em=em, cm=cm, seed=21, **kw)[1][:, 20:]).mean())
                s['g_sd'] = float(Gs[:, 100:150].mean(1).std()); res['test'][f'eye{eye}_m{em:g}_cell{cm:g}'] = s
                print(arm, eye, em, cm, {k: round(v, 3) for k, v in s.items()}, f'{time.time() - t0:.0f}s', flush=True)
        out['arms'][arm] = res
    json.dump(out, open(f'{HERE}/results/moire_gain_f{FSEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
