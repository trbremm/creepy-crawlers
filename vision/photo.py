"""An adapting photoreceptor ring in front of the frozen eye (fly ladder rung 0; Director thread "Direct the vision ladder", log 2026-12-12).

Why: the shelf motion eye reads a still texture as a steady false turn. Schooling the lamina (vision/adapt.py) or the medulla on still scenes
(vision/stillmed.py) removed only a quarter to a third of it. Taking the still texture out of the INPUT before any point hears it works:
the hand Weber filter  y = 0.45 + 0.45 (x - LP)/(LP + 0.05), LP a 20-tick running mean of the column's light,  gives false-motion sd
0.014-0.021 and keeps the signal in dim light (log 2026-12-12, rung 2b entry). That filter is the SCAFFOLD (teacher and control); this school
replaces it with a volume.

PHOTORECEPTOR: one ring of shelf-format column parts (eye.Part, one input), schooled with density-averaged links at a new density each batch
(0.5, 1, 2, 3x, jitter), output per column = the teacher's y. It is its own strip: the lamina gets only its read-out, column by column, as
its brightness input (a port join, no hearing across), so the frozen lamina and medulla run exactly as on the shelf.
Scenes: lamina.scenes (mixed moving), a third still, light level 0.3-1.6, contrast 0.4-1.6, a quarter with a whole-eye light step.
Test (48 fresh drums): false motion, offset, signal at a 0.2 turn, light 0.5/1/1.5, eye (photo + lamina + medulla, one density) at ½/1/2/3x,
medullas: shelf gmed_port_s1_c13 and still-schooled gmed_still_s1; arms: none, hand teacher, learned photoreceptor.
  SEED=1 python -B vision/photo.py   -> runs/gphoto_s<seed>.pt, results/gphoto_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, lamina as LA, drum as DR, adapt as AD
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2000')); N, BATCH, T, TAU = 12, 32, 100, 20.0
MS = [0.5, 1.0, 2.0, 3.0]


def teacher(x):
    """x [B, T, N] -> the hand Weber filter, per column"""
    lp = x[:, 0].clone(); out = []
    for t in range(x.shape[1]):
        lp = lp + (x[:, t] - lp) / TAU; out.append(torch.clamp(0.45 + 0.45 * (x[:, t] - lp) / (lp + 0.05), 0, 1))
    return torch.stack(out, 1)


class Hand:
    def __init__(self): self.lp = None

    def __call__(self, x):
        if self.lp is None: self.lp = x.clone()
        self.lp = self.lp + (x - self.lp) / TAU; return torch.clamp(0.45 + 0.45 * (x - self.lp) / (self.lp + 0.05), 0, 1)


def scenes(B, rng):
    AD.T = T; nst = B // 3; a = LA.scenes(B - nst, T, N, rng); s = LA.scenes(nst, T, N, rng, 'still') + 0.03 * torch.randn(nst, T, N)
    return AD.lighting(torch.clamp(torch.cat([a, s]), 0, 1), rng)


def school():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 1409); net = E.Part(SEED + 500)
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.01'))); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = float(rng.choice(MS)); x = scenes(BATCH, rng); y = teacher(x)
        o = SK.Stack([net.params()], N, m, rng).run(x[..., None], E.W2.NOISE)[:, :, 0]
        loss = ((o[:, 5:] - y[:, 5:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'gphoto s{SEED} step {step} m {m} loss {loss.item():.5f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'gphoto_s{SEED}'); return hist, (time.time() - t0) / 60


class Learned:
    """the photoreceptor ring stepped tick by tick; returns its read-out per column (the lamina's brightness)"""
    def __init__(self, p, m, rng, B): self.S = SK.Stack([p], N, m, rng, jitter=True); self.st = self.S.init(B)

    def __call__(self, x):
        o, self.st = self.S.step(x, self.st); return torch.clamp(o[:, 0][..., None], 0, 1)


@torch.no_grad()
def probe(med, em, light, front, seed=9, B=48, Tn=200):
    """front: None | 'hand' | a photoreceptor part"""
    res = {}
    for amp in (0.0, 0.2):
        rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, 's1', rng)
        D.S = SK.Stack([E.load('glam_s2', 2), E.load(med, 1)], 12, em, rng, [False, True], jitter=True); D.state = D.S.init(B)
        orig = D.S.step; Fr = None if front is None else (Hand() if front == 'hand' else Learned(front, em, np.random.default_rng(seed + 1), B))
        def spy(x, st, _o=orig):
            x = torch.clamp(x * light, 0, 1)
            if Fr is not None: x = Fr(x[..., 0])[..., None] if front == 'hand' else Fr(x)
            return _o(x, st)
        D.S.step = spy; d = np.zeros((B, Tn), np.float32); d[:B // 2] = amp; d[B // 2:] = -amp; F = []
        for t in range(Tn): F.append(D.step(np.zeros(B), d[:, t])[0])
        res[amp] = np.stack(F, 1)[:, 40:]
    still = res[0.0].mean(1); mov = res[0.2]; sig = float((mov[:B // 2].mean() - mov[B // 2:].mean()) / 2)
    return dict(false_sd=float(still.std()), offset=float(still.mean()), signal=sig, snr=sig / max(1e-6, float(still.std())))


@torch.no_grad()
def tests():
    p = E.load(f'gphoto_s{SEED}', SEED + 500); ev = {}
    for m in MS:     # the photoreceptor alone against its teacher, fresh scenes
        rng = np.random.default_rng(5300 + int(10 * m)); x = scenes(96, rng); y = teacher(x); o = SK.Stack([p], N, m, rng, jitter=True).run(x[..., None])[:, :, 0]
        ev[f'alone_m{m:g}_corr'] = float(np.corrcoef(o[:, 5:].flatten(), y[:, 5:].flatten())[0, 1]); ev[f'alone_m{m:g}_rmse'] = float(((o - y)[:, 5:] ** 2).mean().sqrt())
    print({k: round(v, 3) for k, v in ev.items()}, flush=True)
    for med in ('gmed_port_s1_c13', 'gmed_still_s1'):
        for em in (0.5, 1.0, 2.0, 3.0):
            for light in ((0.5, 1.0, 1.5) if em == 2.0 else (1.0,)):
                for arm, front in (('none', None), ('hand', 'hand'), ('learned', p)):
                    if arm == 'hand' and SEED != 1: continue
                    r = probe(med, em, light, front); key = f'{med}_m{em:g}_light{light:g}_{arm}'; ev[key] = r
                    print(key, {a: round(b, 3) for a, b in r.items()}, flush=True)
    return ev


if __name__ == '__main__':
    res = dict(seed=SEED, steps=STEPS)
    if os.environ.get('JOB', 'all') != 'test': res['hist'], res['minutes'] = school()
    res['test'] = tests(); json.dump(res, open(f'{HERE}/results/gphoto_s{SEED}.json', 'w'), indent=1)
