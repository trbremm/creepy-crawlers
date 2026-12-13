"""A medulla that reports LOCAL motion, per column (fly ladder rung 5a; Director thread "Direct the vision ladder", overnight 12-13).

vision/figure_probe.py: the shelf medulla (gmed_port_s*_c13) cannot find a small thing moving on its own against a moving texture from its
per-column read-outs (0.32 of ticks within +-1 column, chance 0.25), and does WORSE on the control where the thing moves with the background
(0.36-0.44): its school only ever showed whole scenes sliding as one (every column had the same target), so a column's read-out is not that
column's motion. Brightness contrast alone finds the bar 0.60-0.64.

School: warm start from gmed_port_s<k>_c13 (the shelf medulla; k = 1, 5, 6), lamina glam_s2 frozen, density-averaged links, density 1 for the
first CURR steps then 1/2/3x (the medulla curriculum, LOG 12-08 17:27). Scenes: a background texture sliding at v_bg plus, in 3/4 of scenes, a
figure (bar 1-1.5 columns, bright or dark) at its own velocity v_fig (sometimes equal to v_bg: camouflage); a new scene every 50-90 ticks.
Target per column: the slide of whatever covers that column (v_fig where the figure dominates, v_bg elsewhere), / VMAX as motion.py.
A quarter of batches are plain motion.scenes (keep the wide-field skill).
Tests: figure location and wide-field sign. The old arm keeps its shelf eye.
The local arm uses LAMW for both tests. For a test-only rerun, supply the training lamina, e.g.
  JOB=test LAMW=glam_bp_s1 LSUF=_bpsign SEED=1 python -B vision/localmed.py
This writes results/gmed_local_bpsign_s1_test.json and preserves the training history.
  SEED=1 python -B vision/localmed.py   -> runs/gmed_local_s<seed>.pt, results/gmed_local_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, motion as MO, figure_probe as FP, stillmed as SM
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS, CURR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1500')), int(os.environ.get('CURR', '300'))
N, BATCH, T, MS = int(os.environ.get('LN', '12')), 32, 100, [1.0, 2.0, 3.0]; LW = float(os.environ.get('LW', '1')); LSUF = os.environ.get('LSUF', '')
LOSS, COLD, OPP = os.environ.get('LOSS', 'mse'), int(os.environ.get('COLD', '0')), float(os.environ.get('OPP', '0')); VMAX = MO.VMAX; SETTLE = 8
LAMW, MEDW = os.environ.get('LAMW', 'glam_s2'), os.environ.get('MEDW', 'gmed_port_s{seed}_c13')   # rung 5d: lamina and warm-start medulla (e.g. glam_bp_s1, gmed_port_s{seed}_bp)   # rung 5b: sign loss, fresh start, share of figures moving against the bg


def scenes(B, rng):
    X = np.zeros((B, T, N), np.float32); Y = np.zeros((B, T, N), np.float32); fresh = np.zeros((B, T), np.float32); x = np.arange(N)
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(50, 91)); tex = MO.texture(N, rng, 'mixed'); g = rng.uniform(0.15, 0.4); fl = rng.uniform(0.3, 0.6)
            vbg = rng.uniform(-0.3, 0.3) * (rng.random() < 0.8); fig = rng.random() < 0.75
            vfig = vbg if rng.random() < 0.2 else (-np.sign(vbg) * rng.uniform(0.12, 0.24) if (vbg != 0 and rng.random() < OPP) else rng.uniform(-0.35, 0.35)); pos = rng.uniform(0, N); amp = rng.choice([-1, 1]) * rng.uniform(0.25, 0.5)
            wid = LW * rng.uniform(0.5, 0.75); sh = 0.0; fresh[b, t:t + SETTLE] = 1
            for k in range(min(h, T - t)):
                sh += vbg; pos = (pos + vfig) % N; img = fl + g * tex(sh); y = np.full(N, vbg / VMAX)
                if fig:
                    dd = np.remainder(x - pos + N / 2, N) - N / 2; bump = np.exp(-dd ** 2 / (2 * wid ** 2)); img = img + amp * bump
                    y = np.where(bump > 0.5, vfig / VMAX, y)
                X[b, t + k] = np.clip(img + 0.03 * rng.standard_normal(N), 0, 1); Y[b, t + k] = y
            t += h
    return torch.tensor(X), torch.tensor(Y), torch.tensor(fresh)


def school():
    pl = E.load(LAMW, 2); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 1607); net = E.Part(SEED + 200)
    if not COLD: net.load_state_dict(torch.load(f'{HERE}/runs/{MEDW.format(seed=SEED)}.pt', map_location='cpu')['state'])
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.003'))); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS))
        if rng.random() < 0.25: x, yv, fresh = MO.scenes(BATCH, T, N, rng); y = yv[..., None].expand(BATCH, T, N)
        else: x, y, fresh = scenes(BATCH, rng)
        o = SK.Stack([pl, net.params()], N, m, rng, [False, True]).run(x[..., None], E.W2.NOISE)[:, :, 1]; mk = (1 - fresh)[..., None]
        if LOSS == 'sign':   # rung 5b: only the DIRECTION of each column's motion, which survives texture loudness; still columns pulled to 0
            sg = torch.sign(y) * (y.abs() > 0.05); mv = (sg != 0).float()
            loss = ((torch.nn.functional.softplus(-4 * o * sg) * mv + 0.5 * o ** 2 * (1 - mv)) * mk).sum() / (mk.sum() * N)
        else: loss = (((o - y) ** 2) * mk).sum() / (mk.sum() * N)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'gmed_local s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'gmed_local{LSUF}_s{SEED}'); return hist, (time.time() - t0) / 60


def probe(med, lamina=LAMW):
    """Run the figure locators with an explicit frozen eye pair."""
    res = {}
    for em in (1.0, 2.0, 3.0):
        for cond in ('still', 'moving', 'camo'):
            rng = np.random.default_rng(1077 + int(em))
            M, _, P = FP.world(96, 140, rng, cond, em, lamina=lamina, medulla=med)
            M, P = M[:, 20:], P[:, 20:]
            dev = np.abs(M - M.mean(-1, keepdims=True))
            res[f'm{em:g}_{cond}'] = dict(raw=FP.score(dev.argmax(-1), P))
    return res


def evaluate(med, lamina):
    return dict(lamina=lamina, medulla=med, figure=probe(med, lamina),
                signs=SM.sign_scores(med, lamina))


if __name__ == '__main__':
    out = dict(seed=SEED)
    testing = os.environ.get('JOB') == 'test'
    if not testing:
        out.update(steps=STEPS, curr=CURR)
        out['hist'], out['minutes'] = school()
    local = f'gmed_local{LSUF}_s{SEED}'
    out['old'] = evaluate(f'gmed_port_s{SEED}_c13', 'glam_s2')
    out['local'] = evaluate(local, LAMW)
    for name in ('old', 'local'):
        print(name, out[name], flush=True)
    suffix = '_test' if testing else ''
    with open(f'{HERE}/results/{local}{suffix}.json', 'w') as f:
        json.dump(out, f, indent=1)
