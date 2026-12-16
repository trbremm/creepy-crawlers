"""Rung 5c: a SHARP lamina (Director thread "Direct the vision ladder", 12-13 night).
lamina_blur.py: the hand two-neighbour motion detector knows a one-column figure's direction 0.74-0.80 on the raw image but only 0.57-0.60
on the shelf lamina glam_s2's read-outs: the lamina already smears the image over neighbouring columns. Its school (gap.py STAGE=lamina,
target = each column's own brightness change, lamina.target) only showed wide textures, where a neighbour's change is nearly one's own,
so pooling cost nothing. This school keeps the same target and port but adds small figures and fine detail (localmed.scenes: a bar of
1-1.5 columns over a texture, its own speed), warm start from glam_s2, density-averaged links, 1-3x after a density-1 start.
Test: the hand detector on the new lamina (direction under the figure, figure_probe 'oppose', 1-3x) and the old lamina target error.
  SEED=1 python -B vision/sharplam.py  -> runs/glam_sharp_s<seed>.pt, results/glam_sharp_s<seed>.json
Bar: hand-on-lamina direction >= 0.72 at 1-3x in 3/3 (raw image 0.74-0.80), target error on plain scenes within 10% of glam_s2."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, lamina as LA, localmed as LM, figure_probe as FP, oppose as O
torch.set_num_threads(1)
SEED, STEPS, CURR, N, BATCH = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1000')), 200, 12, 32
TGT = os.environ.get('TGT', 'change')   # change: lamina.target (one-tick change, x4, as glam_s2); bp: band-pass 3 (x - LP5(x)), the hand detector's input
NAME = 'glam_sharp' if TGT == 'change' else 'glam_bp'


def target(x):
    if TGT == 'change': return LA.target(x)
    l = x[:, 0]; out = []
    for t in range(x.shape[1]): l = l + (x[:, t] - l) / 5; out.append(x[:, t] - l)
    return torch.clamp(3 * torch.stack(out, 1), -1, 1)


def school():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 4411); net = E.Part(SEED)
    net.load_state_dict(torch.load(f'{HERE}/runs/glam_s2.pt', map_location='cpu')['state'])
    opt = torch.optim.Adam(net.parameters(), lr=0.003); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice([1.0, 2.0, 3.0]))
        x = LM.scenes(BATCH, rng)[0][:, :80] if rng.random() < 0.6 else LA.scenes(BATCH, 80, N, rng)
        y = target(x); out = SK.Stack([net.params()], N, m, rng).run(x[..., None], E.W2.NOISE)[:, :, 0]
        loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'{NAME} s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'{NAME}_s{SEED}'); return hist


def test(name, seed):
    p = E.load(name, seed); r = {}
    for em in (1.0, 2.0, 3.0):
        rng = np.random.default_rng(2077 + int(em)); _, X, P = FP.world(96, 140, rng, 'oppose', em); vfig = FP.LAST['vfig']
        S = SK.Stack([p], N, em, np.random.default_rng(5), [False], jitter=True); st = S.init(96); L = []
        for t in range(X.shape[1]):
            o, st = S.step(torch.tensor(X[:, t])[..., None], st); L.append(o[:, 0].detach().numpy())
        L = np.stack(L, 1); r[f'm{em:g}_dir'] = round(O.sign_acc(O.lp(O.hand_emd(L)[:, 20:], 2), P[:, 20:], vfig), 3)
        rng2 = np.random.default_rng(91 + int(em)); x = LA.scenes(64, 100, N, rng2); y = target(x)
        with torch.no_grad(): out = SK.Stack([p], N, em, rng2, jitter=True).run(x[..., None], E.W2.NOISE)[:, :, 0]
        r[f'm{em:g}_err'] = round(float(((out[:, 5:] - y[:, 5:]) ** 2).mean()), 5)
    return r


if __name__ == '__main__':
    out = dict(seed=SEED)
    if os.environ.get('JOB', 'all') != 'test': out['hist'] = school()
    out['old'] = test('glam_s2', 2); out['sharp'] = test(f'{NAME}_s{SEED}', SEED); print(out['old'], out['sharp'], flush=True)
    json.dump(out, open(f'{HERE}/results/{NAME}_s{SEED}.json', 'w'), indent=1)
