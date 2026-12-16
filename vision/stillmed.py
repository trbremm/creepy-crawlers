"""A medulla that sees nothing when nothing moves (fly ladder rung 2b; Director thread "Direct the vision ladder", log 2026-12-12).

The shelf motion eye (glam_s2 -> gmed_port_s*_c13) reports a steady false turn for a still texture (sd ~0.05 across textures, up to 0.15).
The lamina is not the cause: its still-scene leak is already 0.016-0.024 at 1-3x, and an adapting lamina school (vision/adapt.py) left the
false motion as it was (0.053 vs 0.049). The medulla hears the lamina's hidden points through its distance links, and those still carry the
texture. Its school (vision/gap.py) almost never showed it a still texture: speeds come from cord.line, steps and ramps.

School: warm start from gmed_port_s<k>_c13 (the shelf medulla, k = 1, 5, 6), lamina glam_s2 frozen, density-averaged links, 1x-3x as the
original (½x is a known limit of this eye). Scenes as gap.py (motion.scenes) plus a share STILL of scenes whose speed is 0 throughout, with
light level and contrast varied (as adapt.lighting) in all of them. Same target as gap.py (the true slide, per column).
Test: (a) drum false motion and signal (adapt.drum_probe: 48 fresh drums, eye 1/2/3x, light 0.5/1/1.5); (b) gap.py's sign scores on fresh
scenes (does the motion skill survive?), old medulla against new.
  SEED=1 python -B vision/stillmed.py   -> runs/gmed_still_s<seed>.pt, results/gmed_still_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, motion as MO, adapt as AD
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS, STILL = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1000')), float(os.environ.get('STILL', '0.33'))
N, BATCH, MS = 12, 32, [1.0, 2.0, 3.0]; LAM = ('glam_s2', 2)


def scenes(B, rng, Tn=100):
    x, y, fresh = MO.scenes(B, Tn, N, rng); ns = int(round(STILL * B))
    if ns:
        xs, _, fs = MO.scenes(ns, Tn, N, rng); xs0 = xs.clone()
        # a still scene: freeze each texture where it starts (sensor noise only)
        for b in range(ns):
            t = 0
            for k in range(Tn):
                if fs[b, k] and (k == 0 or not fs[b, k - 1]): t = k
                xs[b, k] = torch.clamp(xs0[b, t] + 0.03 * torch.randn(N), 0, 1)
        x[:ns], y[:ns], fresh[:ns] = xs, 0.0, fs
    AD.T = Tn; x = AD.lighting(x, rng); return x, y, fresh


def school():
    pl = E.load(*LAM); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 1201); net = E.Part(SEED + 200)
    net.load_state_dict(torch.load(f'{HERE}/runs/gmed_port_s{SEED}_c13.pt', map_location='cpu')['state'])
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.003'))); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = float(rng.choice(MS)); x, y, fresh = scenes(BATCH, rng)
        o = SK.Stack([pl, net.params()], N, m, rng, [False, True]).run(x[..., None], E.W2.NOISE)[:, :, 1]; mk = (1 - fresh)[..., None]
        loss = (((o - y[..., None]) ** 2) * mk).sum() / (mk.sum() * N); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'gmed_still s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'gmed_still_s{SEED}'); return hist, (time.time() - t0) / 60


@torch.no_grad()
def sign_scores(med, lamina=LAM[0]):
    pl = E.load(lamina, LAM[1]); pm = E.load(med, 1); ev = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        for n in (12, 32):
            rng2 = np.random.default_rng(7700 + n + int(10 * m)); x, y, fresh = MO.scenes(64, 160, n, rng2, 'mixed', hold=(160, 161))
            o = SK.Stack([pl, pm], n, m, rng2, [False, True], jitter=True).run(x[..., None])[:, :, 1].mean(-1); k = fresh == 0; o, yy = o[k], y[k]
            big = yy.abs() > 0.2; ev[f'm{m:g}_N{n}_sign'] = float(((o > 0) == (yy > 0))[big].float().mean()); ev[f'm{m:g}_N{n}_corr'] = float(np.corrcoef(o, yy)[0, 1])
    return ev


def tests():
    out = {}
    for name, med in (('old', f'gmed_port_s{SEED}_c13'), ('still', f'gmed_still_s{SEED}')):
        r = dict(signs=sign_scores(med), drum={}); print(name, {k: round(v, 3) for k, v in r['signs'].items()}, flush=True)
        for em in (0.5, 1.0, 2.0, 3.0):
            for light in ((0.5, 1.0, 1.5) if em == 2.0 else (1.0,)):
                d = AD.drum_probe(LAM, f's{SEED}', em, light=light, medname=med); r['drum'][f'm{em:g}_light{light:g}'] = d
                print(name, em, light, {a: round(b, 3) for a, b in d.items()}, flush=True)
        out[name] = r
    return out


if __name__ == '__main__':
    res = dict(seed=SEED, steps=STEPS, still=STILL)
    if os.environ.get('JOB', 'all') != 'test': res['hist'], res['minutes'] = school()
    res.update(tests()); json.dump(res, open(f'{HERE}/results/gmed_still_s{SEED}.json', 'w'), indent=1)
