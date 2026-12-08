"""Closing the gap (owner 2026-12-08 15:13 "close the gap"): the stacked motion eye (lamina -> medulla, 88%) against the single ring fed a
hand-made change signal (motion v2, 96%). Every part here follows the density rule (stack.py: links divided by density, density varied per
batch over MS_TRAIN, tested over MS_TEST with jitter).
  STAGE=lamina SEED=s python gap.py                    -> runs/glam_s<s>.pt, results/glam_s<s>.json   (lamina school as lamina.py, density-averaged)
  STAGE=medulla ARM=port|hear SEED=s LSEED=l python gap.py -> runs/gmed_<arm>_s<s>.pt, results/gmed_<arm>_s<s>.json
ARM=hear: the medulla has no input; it hears the lamina only through distance links (as medulla.py, which scored 88%).
ARM=port: in addition, each medulla column gets its own lamina column's read-out, one tick late, as input (the relay that keeps the map:
the insect lamina's cartridge output goes straight into its medulla column)."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, lamina as LA, motion as MO
STAGE, ARM = os.environ.get('STAGE', 'lamina'), os.environ.get('ARM', 'port')
SEED = int(os.environ.get('SEED', '2')); LSEED = int(os.environ.get('LSEED', str(SEED)))
MSENV = os.environ.get('MS', '')
if MSENV: SK.MS_TRAIN = [float(v) for v in MSENV.split(',')]
LAMNAME = os.environ.get('LAMNAME', 'glam')   # which lamina weights: glam (density school) or lamina (old ring school)
CURR = int(os.environ.get('CURR', '0'))   # medulla: the first CURR steps at density 1 only, then varied density (a curriculum)
STEPS = int(os.environ.get('STEPS', '2000' if STAGE == 'lamina' else '3000')); N = 12; BATCH = 32


def train_lamina():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 71); net = E.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = float(rng.choice(SK.MS_TRAIN)); x = LA.scenes(BATCH, 80, N, rng); y = LA.target(x)
        out = SK.Stack([net.params()], N, m, rng).run(x[..., None], E.W2.NOISE)[:, :, 0]
        loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'glam s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'glam_s{SEED}'); p = net.params(True); ev = {}
    with torch.no_grad():
        for m in SK.MS_TEST:
            for n in (6, 12, 32):
                for kind in ('motion', 'bearing', 'flicker'):
                    rng2 = np.random.default_rng(31 * n + len(kind) + int(10 * m)); x = LA.scenes(64, 120, n, rng2, kind); y = LA.target(x)[:, 5:]
                    o = SK.Stack([p], n, m, rng2, jitter=True).run(x[..., None])[:, 5:, 0]
                    ev[f'm{m:g}_N{n}_{kind}'] = dict(corr=float(np.corrcoef(o.flatten().numpy(), y.flatten().numpy())[0, 1]), rmse=float(torch.sqrt(((o - y) ** 2).mean())))
    return f'glam_s{SEED}', hist, ev, time.time() - t0


def lamina_p(): return E.load(f'{LAMNAME}_s{LSEED}', LSEED)


def train_medulla():
    pl = lamina_p(); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 83); net = E.Part(SEED + 200); opt = torch.optim.Adam(net.parameters(), lr=0.01)
    hist = []; t0 = time.time(); ports = [False, ARM == 'port']
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(SK.MS_TRAIN)); x, y, fresh = MO.scenes(BATCH, 100, N, rng)
        o = SK.Stack([pl, net.params()], N, m, rng, ports).run(x[..., None], E.W2.NOISE)[:, :, 1]; mk = (1 - fresh)[..., None]
        loss = (((o - y[..., None]) ** 2) * mk).sum() / (mk.sum() * N); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'gmed {ARM} s{SEED} (lam {LSEED}) step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'gmed_{ARM}_s{SEED}{os.environ.get("SUF", "")}'); pm = net.params(True); ev = {}
    with torch.no_grad():
        for m in SK.MS_TEST:
            for n in (6, 12, 32):
                for kind in ('mixed', 'bar'):
                    rng2 = np.random.default_rng(100 * n + len(kind) + int(10 * m)); x, y, fresh = MO.scenes(64, 160, n, rng2, kind, hold=(160, 161))
                    o = SK.Stack([pl, pm], n, m, rng2, ports, jitter=True).run(x[..., None])[:, :, 1].mean(-1); k = fresh == 0; o, yy = o[k], y[k]
                    big = yy.abs() > 0.2; sl = (yy.abs() > 0.02) & (yy.abs() < 0.2)
                    ev[f'm{m:g}_N{n}_{kind}'] = dict(sign=float(((o > 0) == (yy > 0))[big].float().mean()), sign_slow=float(((o > 0) == (yy > 0))[sl].float().mean()),
                                                     corr=float(np.corrcoef(o.numpy(), yy.numpy())[0, 1]), rmse=float(torch.sqrt(((o - yy) ** 2).mean())))
    return f'gmed_{ARM}_s{SEED}{os.environ.get("SUF", "")}', hist, ev, time.time() - t0


def train_ref():
    """reference under the same rule: ONE ring (stack of 1 layer) fed brightness and the hand-made change 4 db (motion v2's input)"""
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 47); net = E.Part(SEED, 2); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    inp = lambda x: torch.stack([x, 4 * torch.cat([torch.zeros_like(x[:, :1]), x[:, 1:] - x[:, :-1]], 1)], -1)
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(SK.MS_TRAIN)); x, y, fresh = MO.scenes(BATCH, 100, N, rng)
        o = SK.Stack([net.params()], N, m, rng).run(inp(x), E.W2.NOISE)[:, :, 0]; mk = (1 - fresh)[..., None]
        loss = (((o - y[..., None]) ** 2) * mk).sum() / (mk.sum() * N); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'gref s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    suf = os.environ.get('SUF', ''); E.save(net, f'gref_s{SEED}{suf}'); p = net.params(True); ev = {}
    with torch.no_grad():
        for m in SK.MS_TEST:
            for n in (6, 12, 32):
                for kind in ('mixed', 'bar'):
                    rng2 = np.random.default_rng(100 * n + len(kind) + int(10 * m)); x, y, fresh = MO.scenes(64, 160, n, rng2, kind, hold=(160, 161))
                    o = SK.Stack([p], n, m, rng2, jitter=True).run(inp(x))[:, :, 0].mean(-1); k = fresh == 0; o, yy = o[k], y[k]
                    big = yy.abs() > 0.2; sl = (yy.abs() > 0.02) & (yy.abs() < 0.2)
                    ev[f'm{m:g}_N{n}_{kind}'] = dict(sign=float(((o > 0) == (yy > 0))[big].float().mean()), sign_slow=float(((o > 0) == (yy > 0))[sl].float().mean()),
                                                     corr=float(np.corrcoef(o.numpy(), yy.numpy())[0, 1]), rmse=float(torch.sqrt(((o - yy) ** 2).mean())))
    return f'gref_s{SEED}{suf}', hist, ev, time.time() - t0


def main():
    name, hist, ev, sec = train_lamina() if STAGE == 'lamina' else train_ref() if STAGE == 'ref' else train_medulla()
    for k, v in ev.items(): print(name, k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(name=name, stage=STAGE, arm=ARM, seed=SEED, lseed=LSEED, steps=STEPS, curr=CURR, ms_train=SK.MS_TRAIN, sigma=SK.SIGMA, hist=hist, test=ev, minutes=sec / 60),
              open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
