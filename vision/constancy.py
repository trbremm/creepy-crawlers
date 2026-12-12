"""Speed constancy by fitting the eye to a remembered template of the bug's own movement (fly ladder rung 2c; Director thread "Direct the
vision ladder"; person 12-12 22:38: use the latest signal-processing findings as inspiration).

Why: the shelf eye reads the same turn +-70% by texture (vision/gain_probe.py): delay-and-compare detectors report flicker, not speed. With
textures of one spatial frequency the spread halves and the same hand reflex steadies better (vision/constancy_control.py).

Ideas carried over from tonight's ear work:
  * template fit from memory (BOLT tap ear, person: "signal processing should impose a fitting from a memory pattern"): the template is the
    forward cell's prediction of the flow the bug's own movement causes; the least-squares fit of the eye to it is the texture's loudness g;
  * own units (BOLT ear: input in the ball's own noise units): the world's flow is read as r / g;
  * a memory dial (Codex's seam width): the fit forgets with time constant TG;
  * you see what you cause: the bug adds a small known PROBE to its command (a random telegraph, +-A, switching every 3-6 ticks). The probe
    is uncorrelated with the world, so fitting the eye to the probe's predicted flow is not fooled by the reflex cancelling the drum (fitting to
    the whole command would be: in closed loop the reflex is made of the world's flow).
SCAFFOLD (hand, this file): pq = F(q) (a second copy of the frozen forward cell fed the probe only), g = LP_TG(f pq) / LP_TG(pq^2) clipped to
[0.2, 3]; residual r = f - g F(u); reflex = hand leaky integrator of r / g (vision/steady.Hand) or the inverse cell G on r / g.
Arms on fresh episodes (steady.episodes, real drum, frozen shelf eye s1 2x, cells 2x): plain hand integrator (no probe, no fit), probe without
fit (the probe's own cost), probe + fit (+ hand integrator, + G). Gains tuned on dev episodes (rng 31) for each arm; tested on rng 5150+.
  FSEED=1 python -B vision/constancy.py   -> results/constancy_f<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import efference as EF, drum as DR, steady as ST
FSEED = int(os.environ.get('FSEED', '1')); T = ST.T
PHOLD = tuple(int(v) for v in os.environ.get('PHOLD', '3,7').split(','))   # probe hold range (ticks); slow 15,31 matches the drum's timescale (constancy_check.py)
PA = float(os.environ.get('PA', '0.15')); SUFX = os.environ.get('SUFX', '')


def probe_seq(B, rng, A):
    q = np.zeros((B, T), np.float32)
    for b in range(B):
        t, s = 0, rng.choice([-1.0, 1.0])
        while t < T: h = int(rng.integers(*PHOLD)); q[b, t:t + h] = s * A; s = -s if rng.random() < 0.8 else s; t += h
    return q


@torch.no_grad()
def board(pf, pg, d, c, arm, a=1.5, tau=1.0, A=PA, TG=30.0, eye='s1', em=2.0, cm=2.0, seed=12, gtrue=False, mirror=False):
    """arm: 'plain' | 'probe' (probe, no fit) | 'fit' (probe + fit, hand integrator) | 'fitG' (probe + fit, inverse cell G)"""
    B = d.shape[0]; rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, eye, rng); Fc = ST.Strip(pf, cm, rng, B); Fq = ST.Strip(pf, cm, rng, B)
    R = ST.Strip(pg, cm, rng, B) if arm == 'fitG' else ST.Hand(a, tau, B)
    q = probe_seq(B, np.random.default_rng(seed + 7), A) if arm != 'plain' else np.zeros((B, T), np.float32)
    u = np.zeros(B, np.float32); sfq = np.zeros(B); sqq = np.full(B, 1e-3); g = np.ones(B); V, W, Gs = [], [], []
    for t in range(T):
        f, v, w = D.step(u, d[:, t]); f = -f if mirror else f
        p = Fc(torch.tensor(u)).numpy(); pq = Fq(torch.tensor(q[:, t - 1] if t else q[:, 0])).numpy()
        if arm in ('fit', 'fitG'):
            sfq += (f * pq - sfq) / TG; sqq += (pq * pq - sqq) / TG; g = np.clip(sfq / np.maximum(sqq, 1e-4), 0.2, 3.0) if t > 10 else np.ones(B)
        r = (f - g * p) / g
        refl = torch.clamp(R(torch.tensor(-r, dtype=torch.float32)) / EF.UIN, -1, 1).numpy()
        u = np.clip(c[:, t] + refl + q[:, t], -1, 1).astype(np.float32); V.append(v); W.append(w); Gs.append(g.copy())
    return np.stack(V, 1), np.stack(W, 1), np.stack(Gs, 1)


def score(V, W, d, c, W0):
    s = ST.score(V, W, d, c, W0); return s


def wobble(pf, pg, arm, B=32, **kw):
    z = np.zeros((B, T), np.float32); V, W, _ = board(pf, pg, z, z, arm, seed=21, **kw); return float(np.abs(W[:, 20:]).mean())


def tune(pf, pg, arm):
    rng = np.random.default_rng(31); d, c = ST.episodes(32, rng); _, W0, _ = board(pf, pg, np.zeros_like(d), c, 'plain', a=0.0)
    grid = []
    for a in ((1.0, 1.5, 2.0, 3.0) if arm != 'fitG' else (1.0,)):
        for tau in ((1.0, 3.0, 10.0) if arm != 'fitG' else (1.0,)):
            for TG in ((30.0, 80.0, 200.0) if arm in ('fit', 'fitG') else (30.0,)):
                V, W, _ = board(pf, pg, d, c, arm, a, tau, TG=TG); s = score(V, W, d, c, W0); s.update(a=a, tau=tau, TG=TG); grid.append(s)
    ok = [s for s in grid if 0.85 <= s['kept'] <= 1.2] or grid; return min(ok, key=lambda s: s['slip']), grid


def main():
    pf = torch.load(f'{HERE}/runs/eff_fwd_s{FSEED}.pt'); pg = torch.load(f'{HERE}/runs/eff_inv_s{FSEED}.pt'); out = dict(fseed=FSEED, arms={}); t0 = time.time()
    for arm in os.environ.get('ARMS', 'plain,probe,fit,fitG').split(','):
        best, grid = tune(pf, pg, arm); kw = dict(a=best['a'], tau=best['tau'], TG=best['TG']); res = dict(tuned=kw, dev=best, test={})
        for eye, em in (('s1', 2.0), ('s1', 1.0), ('s1', 3.0), ('s5', 2.0)):
            rng = np.random.default_rng(5150 + int(em) + int(eye[1:])); d, c = ST.episodes(48, rng)
            _, W0, _ = board(pf, pg, np.zeros_like(d), c, 'plain', a=0.0, eye=eye, em=em)
            for cm in ((0.5, 1.0, 2.0, 3.0) if (eye, em) == ('s1', 2.0) else (2.0,)):
                V, W, Gs = board(pf, pg, d, c, arm, eye=eye, em=em, cm=cm, **kw); s = score(V, W, d, c, W0)
                s['wobble'] = wobble(pf, pg, arm, eye=eye, em=em, cm=cm, **kw); s['g_sd_across_drums'] = float(Gs[:, 100:150].mean(1).std())
                res['test'][f'eye{eye}_m{em:g}_cell{cm:g}'] = s
                print(arm, eye, em, cm, {k: round(v, 3) for k, v in s.items()}, f'{time.time() - t0:.0f}s', flush=True)
        out['arms'][arm] = res
    json.dump(out, open(f'{HERE}/results/constancy_f{FSEED}{SUFX}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
