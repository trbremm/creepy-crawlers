"""Rung 5e: a TWO-LAYER medulla, delay + compare (owner's choice 12-13 08:58 on the Director card; thread "Direct the vision ladder").
Rung 5d (LOG 2026-12-13 rung-5d): the band-pass lamina glam_bp carries a one-column figure's direction (hand two-neighbour detector
0.64-0.74), but no one-layer medulla reads it out per column (15 schools <= 0.63). The earlier motion work (vision.md, strat.py) needed a
delayed second stratum: a motion detector compares a column's signal with its neighbour's signal from a moment ago.
Eye: lamina glam_bp_s<L> (frozen) -> D (delay layer, hears the lamina's read-out one tick late through the column port) -> C (compare layer,
hears D's read-out one tick late through its port and both lower layers through distance links). Both D and C are the shelf slice part
(bug/leg.Part, 16 points), density-averaged links (stack.py), schooled together; C's read-out is the eye's per-column motion.
Target as localmed.py: figure batches -> the DIRECTION of each column's slide (softplus sign loss, still columns pulled to 0), half the
figures moving against the background; a quarter wide-field batches (motion.scenes) -> the slide itself (MSE), to keep the turning skill.
Warm start: C from gmed_port_s<seed>_bp (WARM=1) or fresh; D fresh. CURR steps at density 1, then 1/2/3x.
Tests: direction under a one-column figure (oppose.sign_acc via figure_probe 'oppose'), opposition locator, camouflage, wide-field sign
(motion.scenes, N12/N32, 1/2/3x and 1/2x).
  SEED=1 LSEED=1 python -B vision/twolayer.py -> runs/gmed2_d_s<seed>.pt, runs/gmed2_c_s<seed>.pt, results/gmed2_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, motion as MO, localmed as LM, figure_probe as FP, oppose as O
torch.set_num_threads(1)
SEED, LSEED = int(os.environ.get('SEED', '1')), int(os.environ.get('LSEED', '1'))
STEPS, CURR, WARM, SUF = int(os.environ.get('STEPS', '2000')), int(os.environ.get('CURR', '300')), int(os.environ.get('WARM', '1')), os.environ.get('SUF', '')
N, BATCH, T = 12, 32, 100; LAM = f'glam_bp_s{LSEED}'


def school():
    pl = E.load(LAM, LSEED); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 5151)
    D, C = E.Part(SEED + 300), E.Part(SEED + 400)
    if WARM: C.load_state_dict(torch.load(f'{HERE}/runs/gmed_port_s{SEED}_bp.pt', map_location='cpu')['state'])
    opt = torch.optim.Adam(list(D.parameters()) + list(C.parameters()), lr=float(os.environ.get('LR', '0.003'))); hist = []; t0 = time.time()
    LM.OPP = 0.5
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice([1.0, 2.0, 3.0])); wide = rng.random() < 0.25
        if wide: x, yv, fresh = MO.scenes(BATCH, T, N, rng); y = yv[..., None].expand(BATCH, T, N)
        else: x, y, fresh = LM.scenes(BATCH, rng)
        o = SK.Stack([pl, D.params(), C.params()], N, m, rng, [False, True, True]).run(x[..., None], E.W2.NOISE)[:, :, 2]; mk = (1 - fresh)[..., None]
        if wide: loss = (((o - y) ** 2) * mk).sum() / (mk.sum() * N)
        else:
            sg = torch.sign(y) * (y.abs() > 0.05); mv = (sg != 0).float()
            loss = ((torch.nn.functional.softplus(-4 * o * sg) * mv + 0.5 * o ** 2 * (1 - mv)) * mk).sum() / (mk.sum() * N)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(list(D.parameters()) + list(C.parameters()), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, wide=bool(wide), loss=round(loss.item(), 5))); print(f'gmed2 s{SEED} step {step} m {m} {"wide" if wide else "fig"} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(D, f'gmed2_d_s{SEED}{SUF}'); E.save(C, f'gmed2_c_s{SEED}{SUF}'); return hist


def eye_two(dname, cname):
    pl, pd, pc = E.load(LAM, LSEED), E.load(dname, 1), E.load(cname, 1)
    return lambda n, em, rng: (SK.Stack([pl, pd, pc], n, em, rng, [False, True, True], jitter=True), 2)


def eye_one(med):
    pl, pm = E.load(LAM, LSEED), E.load(med, 1)
    return lambda n, em, rng: (SK.Stack([pl, pm], n, em, rng, [False, True], jitter=True), 1)


def test(eye):
    r = {}
    with torch.no_grad():
        for em in (1.0, 2.0, 3.0):
            FP.EYE = eye
            for cond in ('oppose', 'camo'):
                rng = np.random.default_rng(2077 + int(em)); M, X, P = FP.world(96, 140, rng, cond, em); M, P = M[:, 20:], P[:, 20:]; vfig = FP.LAST['vfig']
                loc = O.locators(M, O.hand_emd(X)[:, 20:])
                r[f'm{em:g}_{cond}_opp'] = round(FP.score(loc['opp'], P), 3)
                if cond == 'oppose': r[f'm{em:g}_dir'] = round(O.sign_acc(O.lp(M, 2), P, vfig), 3)
            FP.EYE = None
        for em in (0.5, 1.0, 2.0, 3.0):
            for n in (12, 32):
                rng2 = np.random.default_rng(7700 + n + int(10 * em)); x, y, fresh = MO.scenes(64, 160, n, rng2, 'mixed', hold=(160, 161))
                S, RO = eye(n, em, rng2); o = S.run(x[..., None])[:, :, RO].mean(-1); k = fresh == 0; o, yy = o[k], y[k]
                big = yy.abs() > 0.2; r[f'm{em:g}_N{n}_wide'] = round(float(((o > 0) == (yy > 0))[big].float().mean()), 3)
    return r


if __name__ == '__main__':
    out = dict(seed=SEED, lseed=LSEED, steps=STEPS, curr=CURR, warm=WARM)
    if os.environ.get('JOB', 'all') != 'test': out['hist'] = school()
    out['one'] = test(eye_one(f'gmed_port_s{SEED}_bp')); print('one', out['one'], flush=True)
    out['two'] = test(eye_two(f'gmed2_d_s{SEED}{SUF}', f'gmed2_c_s{SEED}{SUF}')); print('two', out['two'], flush=True)
    json.dump(out, open(f'{HERE}/results/gmed2_s{SEED}{SUF}.json', 'w'), indent=1)
