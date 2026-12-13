"""Light adaptation, rung 1b of the fly ladder (vision/PLAN_flyvision.md; Director thread "Direct the vision ladder", log 2026-12-12).

Why: the shelf motion eye (lamina glam_s2 -> medulla gmed_port_s*_c13) reports a steady FALSE motion for a still texture (sd 0.051 across
48 textures, up to 0.15; a real drum turn of 0.2 gives 0.27), and that caps every steadying reflex above it (log 2026-12-12 21:38). A hand
adaptation in front of the eye (input 0.45 + x - LP_10(x)) cut it to 0.017. That hand filter is the SCAFFOLD to beat; this school replaces it
with the lamina itself.

ADAPTING LAMINA: the same shelf-format column part as glam (eye.Part, one input), warm-started from glam_s<k>, schooled with density-averaged
links at a new density each batch (0.5, 1, 2, 3x, jitter; stack.Stack), on scenes the old lamina never saw:
  - light level and contrast vary per scene: x' = clip(L (0.5 + c (x - 0.5)) ...), L in [0.3, 1.6], c in [0.4, 1.6];
  - a third of the scenes are STILL (a fixed texture, sensor noise only), some with a sudden step of the whole light level;
  - target = Weber change: 4 (b(t) - b(t-1)) / (2 Lbar) clipped, Lbar = the column's slow mean light (tau 20 ticks), so the same
    movement gives the same answer in dim and bright light, and a still scene gives 0 once adapted (a light step gives a transient).
  - still scenes weigh WS = 3 in the loss.
Test (fresh scenes, never trained), under the FROZEN shelf medulla (no medulla retraining; does the new rung drop in?):
  drum false motion (still drum, 48 textures: sd across drums of the eye's mean, and |mean|) and signal (drum turning +-0.2), eye at ½/1/2/3x,
  medullas s1, s5; arms: old lamina glam_s<k>, old lamina + hand adaptation (scaffold), adapting lamina.
  SEED=2 python -B vision/adapt.py         (SEED = the glam seed it starts from: 2, 3, 4) -> runs/alam_s<seed>.pt, results/alam_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DERIV'] = '0'
import eye as E, stack as SK, lamina as LA, drum as DR
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS = int(os.environ.get('SEED', '2')), int(os.environ.get('STEPS', '1500')); N, BATCH, T, TAU, WS = 12, 32, 80, 20.0, 3.0
MS = [0.5, 1.0, 2.0, 3.0]; JOB = os.environ.get('JOB', 'all')


def lighting(x, rng):
    """per scene light level L and contrast c; a share get a step of the whole light level mid-scene"""
    B = x.shape[0]; L = torch.tensor(rng.uniform(0.3, 1.6, B), dtype=torch.float32)[:, None, None]
    c = torch.tensor(rng.uniform(0.4, 1.6, B), dtype=torch.float32)[:, None, None]
    y = L * (0.5 + c * (x - 0.5))
    step = rng.random(B) < 0.25
    for b in np.nonzero(step)[0]: t0 = int(rng.integers(20, T - 20)); y[b, t0:] = y[b, t0:] * float(rng.uniform(0.5, 1.8))
    return torch.clamp(y, 0, 1)


def target(x):
    """Weber change: 4 db / (2 Lbar), Lbar a slow running mean of the column's light"""
    B, Tn, Nn = x.shape; lb = x[:, 0].clone(); out = [torch.zeros(B, Nn)]
    for t in range(1, Tn):
        lb = lb + (x[:, t] - lb) / TAU; out.append(torch.clamp(4 * (x[:, t] - x[:, t - 1]) / (2 * lb + 0.1), -1, 1))
    return torch.stack(out, 1)


def scenes(B, rng):
    nst = B // 3; a = LA.scenes(B - nst, T, N, rng); s = LA.scenes(nst, T, N, rng, 'still') + 0.03 * torch.randn(nst, T, N)
    x = lighting(torch.cat([a, s]), rng); w = torch.cat([torch.ones(B - nst), torch.full((nst,), WS)]); return x, w


def school():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 913); net = E.Part(SEED)
    net.load_state_dict(torch.load(f'{HERE}/runs/glam_s{SEED}.pt', map_location='cpu')['state'])
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.005'))); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = float(rng.choice(MS)); x, w = scenes(BATCH, rng); y = target(x)
        out = SK.Stack([net.params()], N, m, rng).run(x[..., None], E.W2.NOISE)[:, :, 0]
        loss = (((out[:, 5:] - y[:, 5:]) ** 2).mean((1, 2)) * w).sum() / w.sum()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'alam s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'alam_s{SEED}'); return hist, (time.time() - t0) / 60


class HandAdapt:
    """the scaffold: brightness -> 0.45 + x - LP_10(x), per column"""
    def __init__(self): self.lp = None

    def __call__(self, x):
        if self.lp is None: self.lp = x.clone()
        self.lp = self.lp + (x - self.lp) / 10.0; return torch.clamp(0.45 + (x - self.lp), 0, 1)


@torch.no_grad()
def drum_probe(lam, med, em, hand=False, light=1.0, seed=9, B=48, Tn=200, medname=None):
    """the eye's mean report per drum, still drum vs drum turning +-0.2; light scales the scene brightness"""
    res = {}
    for amp in (0.0, 0.2):
        rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, med, rng)
        pl = E.load(*lam); pm = E.load(medname or DR.EYES[med], int(med[1:]) + (200 if medname else 0)); D.S = SK.Stack([pl, pm], 12, em, rng, [False, True], jitter=True); D.state = D.S.init(B)
        orig = D.S.step; H = HandAdapt() if hand else None
        def spy(x, st, _o=orig): x = torch.clamp(x * light, 0, 1); return _o(H(x) if H else x, st)
        D.S.step = spy; d = np.zeros((B, Tn), np.float32); d[:B // 2] = amp; d[B // 2:] = -amp; F = []
        for t in range(Tn): F.append(D.step(np.zeros(B), d[:, t])[0])
        F = np.stack(F, 1)[:, 40:]; res[amp] = F
    still = res[0.0].mean(1); mov = res[0.2]
    sig = float((mov[:B // 2].mean() - mov[B // 2:].mean()) / 2)
    return dict(false_sd=float(still.std()), false_absmean=float(np.abs(still).mean()), offset=float(still.mean()), signal=sig,
                snr=sig / max(1e-6, float(still.std())), signal_spread=float(mov[:B // 2].mean(1).std()))


@torch.no_grad()
def lamina_tests(lam):
    """the lamina alone on fresh scenes: corr with the Weber target (moving scenes), static leak (still scenes), by density"""
    ev = {}; p = E.load(*lam)
    for m in MS:
        rng = np.random.default_rng(4100 + int(10 * m)); x, w = scenes(96, rng); y = target(x)
        o = SK.Stack([p], N, m, rng).run(x[..., None])[:, :, 0]; mv = w == 1
        a, b = o[mv][:, 5:].flatten().numpy(), y[mv][:, 5:].flatten().numpy()
        ev[f'm{m:g}_corr_weber'] = float(np.corrcoef(a, b)[0, 1])
        ev[f'm{m:g}_still_leak'] = float(o[~mv][:, 30:].mean(1).abs().mean())     # |time-mean| per column in still scenes
    return ev


def tests():
    out = dict(seed=SEED, lamina={}, drum={})
    for name, lam, hand in (('old', (f'glam_s{SEED}', SEED), False), ('old_hand', (f'glam_s{SEED}', SEED), True), ('adapt', (f'alam_s{SEED}', SEED), False)):
        if not hand: out['lamina'][name] = lamina_tests(lam); print(name, {k: round(v, 3) for k, v in out['lamina'][name].items()}, flush=True)
        for med in ('s1', 's5'):
            for em in ((0.5, 1.0, 2.0, 3.0) if med == 's1' else (2.0,)):
                for light in ((0.5, 1.0, 1.5) if (med, em) == ('s1', 2.0) else (1.0,)):
                    r = drum_probe(lam, med, em, hand, light); k = f'{name}_med{med}_m{em:g}_light{light:g}'; out['drum'][k] = r
                    print(k, {a: round(b, 3) for a, b in r.items()}, flush=True)
    return out


if __name__ == '__main__':
    res = {}
    if JOB in ('all', 'school'): res['hist'], res['minutes'] = school()
    if JOB in ('all', 'test'): res.update(tests())
    sfx = '' if JOB == 'all' else '_' + JOB
    json.dump(res, open(f'{HERE}/results/alam_s{SEED}{sfx}.json', 'w'), indent=1)
