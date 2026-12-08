"""Medulla school (vision/PLAN.md, revision 2, step 2): a motion layer stacked on the FROZEN lamina.
Two-layer column stack (strat.py with equal spacing, MOIRE=0, no hold, no delay): layer 0 = the trained lamina part (lamina.py, frozen;
it hears brightness), layer 1 = the medulla part (trained), at radius offset RHO, with NO input of its own: it hears only the lamina,
through links set by distance. Target as motion.py: every medulla column outputs v / 0.5 (wide-field turning); the eye's number is the mean.
Arms: LAM=trained (lamina seed = SEED) | LAM=random (the lamina part's untrained start, frozen: does the lamina school matter?).
  LAM=trained SEED=1 python medulla.py     -> runs/medulla_<lam>_s<seed>.pt, results/medulla_<lam>_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['MOIRE'] = '0'; os.environ['DELAY'] = '0'; os.environ['DERIV'] = '0'
import eye as E, motion as MO, strat as SR, lamina as LA
SEED, STEPS, NTRAIN, LAM = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('N', '12')), os.environ.get('LAM', 'trained')
BATCH, T = 32, 100


LSEED = int(os.environ.get('LSEED', str(SEED)))   # which lamina seed to stack on (lamina s1 failed to learn)


def lamina_params(seed): return LA.load(LSEED) if LAM == 'trained' else E.Part(seed).params(True)


def stack(pl, pm, N):
    S = SR.Strat([pl, pm], N); S.in1 = False; return S


def train(pl):
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 83); net = E.Part(SEED + 200); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x, y, fresh = MO.scenes(BATCH, T, NTRAIN, rng); _, b = stack(pl, net.params(), NTRAIN).run(x, E.W2.NOISE); m = (1 - fresh)[..., None]
        loss = (((b - y[..., None]) ** 2) * m).sum() / (m.sum() * NTRAIN); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'medulla {LAM} s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/medulla_{LAM}_s{SEED}.pt'); return net.params(True), hist, time.time() - t0


@torch.no_grad()
def score(pl, pm, N, rng, kind, B=64, T=160):
    x, y, fresh = MO.scenes(B, T, N, rng, kind, hold=(T, T + 1)); _, b = stack(pl, pm, N).run(x); o = b.mean(-1); m = fresh == 0; o, y = o[m], y[m]
    big = y.abs() > 0.2; sl = (y.abs() > 0.02) & (y.abs() < 0.2)
    return dict(rmse=float(torch.sqrt(((o - y) ** 2).mean())), sign=float(((o > 0) == (y > 0))[big].float().mean()),
                sign_slow=float(((o > 0) == (y > 0))[sl].float().mean()), corr=float(np.corrcoef(o.numpy(), y.numpy())[0, 1]))


def main():
    pl = lamina_params(SEED); pm, hist, sec = train(pl)
    ev = {f'N{N}_{k}': score(pl, pm, N, np.random.default_rng(100 * N + len(k)), k) for N in (6, 8, 12, 16, 24, 32) for k in ('mixed', 'blobs', 'gratings', 'bar')}
    for k, v in ev.items(): print(f'medulla {LAM} s{SEED}', k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(lam=LAM, lseed=LSEED, seed=SEED, steps=STEPS, n_train=NTRAIN, rho=SR.RHO, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/medulla_{LAM}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
