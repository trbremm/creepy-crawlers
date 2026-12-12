"""Steadying cell S, schooled in a dream run by the frozen forward cell (vision/PLAN_flyvision.md rung 4c; Director thread "Direct the
vision ladder", log 2026-12-12 21:33 for why).

The optomotor board (vision/optomotor.py) steadies badly with the inverse cell G as its reflex: late, too small at rest, and it wobbles in
a still drum because it chases the eye's slow wander (sd 0.09, tick-to-tick correlation 0.97). G was schooled open loop, on large wanted
flows, with a command penalty. S is schooled where the reflex lives: in the closed loop, every tick, with the copy.

DREAM (no drum, no eye, nothing hand-made about the world): the frozen forward cell F stands in for eye + body (the person's "two-way
route": what F learned from babbling is the world the reflex practises in).
    seen   f(t) = F_world(u(t-1) - d(t)/G_TURN) + n(t)       the drum's turn is seen as if the bug had turned the other way
    copy   p(t) = F_copy(u(t-1))                               the same frozen cell at another density (density drift = model error)
    reflex u(t) = c(t) + S(-(f - p))                           S on the standard port, warm-started from G of the same seed
n(t) = REAL eye wander: traces the frozen eye reported in a still drum (recorded once, training seeds only). Drum steps and voluntary turns
as optomotor.episodes. Loss: (f - n)^2 while the drum turns (slip, seen) + 0.25 (u - c)^2 while it is still (do not wobble, do not fight a
voluntary turn). Density-averaged links, cell density per batch from 0.5/0.75/1/2/3x (jitter 0.05).

TEST (real drum, real frozen eye, fresh episodes and textures; nothing from the dream): the board of optomotor.py with S in place of G,
against (a) G (the 12-12 board), (b) the hand scaffold H: a leaky integrator of -r with gain a and time constant tau, tuned on dev episodes
(the bar to beat), (c) no reflex. Plus still-drum wobble and voluntary turn kept.
  JOB=school SEED=1 python -B vision/steady.py   -> runs/steady_s<seed>.pt, results/steady_school_s<seed>.json
  JOB=hand python -B vision/steady.py            -> results/steady_hand.json (H tuned on dev episodes, seed 1 F)
  JOB=test SEED=1 python -B vision/steady.py     -> results/steady_test_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import efference as EF, drum as DR, density as DN, optomotor as OM
ESUF = os.environ.get('ESUF', '')   # the eye's suffix for F and G weights (efference.py ESUF, drum.py VEYE)
JOB, SEED = os.environ.get('JOB', 'school'), int(os.environ.get('SEED', '1')); STEPS = int(os.environ.get('STEPS', '600'))
T, BATCH, LAM = 300, 16, 0.25; SUF = os.environ.get('SUF', '')


def episodes(B, rng):
    d = np.zeros((B, T), np.float32); c = np.zeros((B, T), np.float32)
    for b in range(B):
        t = 0
        while t < 150: h = int(rng.integers(30, 60)); d[b, t:min(t + h, 150)] = rng.uniform(-0.25, 0.25); t += h
        t = 150
        while t < T:
            h = int(rng.integers(20, 41)); c[b, t:t + h] = rng.choice([-0.5, 0.5]); t += h + int(rng.integers(10, 30))
    return d, c[:, :T]


def wander_bank(n, rng, ms=(1.0, 2.0, 3.0)):
    """real eye wander: what the frozen eye s1 reports in a still drum with no turning (new textures every 60-120 ticks)"""
    return np.concatenate([DR.record(n // len(ms), T, rng, 's1', m)['f'] for m in ms])


class Strip:
    def __init__(self, p, m, rng, B):
        self.st = DN.DenseStrip([None if s == 'F' else p for s in EF.LAY], m, True, rng); self.h = self.st.zeros(B); self.B = B

    def __call__(self, x):
        fld = torch.stack([EF.UIN * x, torch.zeros(self.B)], 1)[:, None]
        self.h, ar = self.st.step(self.h, EF.PT.turn(fld, 'half')); return ar[:, EF.OUT, 0]


def dream(ps, pf, d, c, n, m, mw, mc, rng):
    B = d.shape[0]; S, Fw, Fc = Strip(ps, m, rng, B), Strip(pf, mw, rng, B), Strip(pf, mc, rng, B)
    u = torch.zeros(B); loss_s, loss_v = [], []; still = (torch.arange(T) >= 150)
    for t in range(T):
        f = Fw(u - d[:, t] / DR.G_TURN) + n[:, t]; p = Fc(u); r = f - p
        u = torch.clamp(c[:, t] + S(-r) / EF.UIN, -1, 1)
        if t >= 20: (loss_v if still[t] else loss_s).append(((f - n[:, t]) ** 2) if not still[t] else ((u - c[:, t]) ** 2))
    return torch.stack(loss_s).mean() + LAM * torch.stack(loss_v).mean()


def school():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 707); t0 = time.time()
    pf = torch.load(f'{HERE}/runs/eff_fwd{ESUF}_s{SEED}.pt'); bank = torch.tensor(wander_bank(384, rng), dtype=torch.float32)
    print(f'wander bank {tuple(bank.shape)} sd {bank[:, 20:].std():.3f} {time.time() - t0:.0f}s', flush=True)
    net = EF.Cell(SEED + 80, init=None); g = torch.load(f'{HERE}/runs/eff_inv{ESUF}_s{SEED}.pt'); logit = lambda v: torch.log(v.clamp(1e-3, 1 - 1e-3) / (1 - v.clamp(1e-3, 1 - 1e-3)))
    with torch.no_grad():
        net.p.r_raw.copy_(logit(g['r'])); net.p.th.copy_(g['th']); net.p.z_raw.copy_(logit(g['z']))
        for k in ('B', 'G', 'A', 'base'): getattr(net.p, k).copy_(g[k])
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.003'))); hist = []
    for step in range(1, STEPS + 1):
        d, c = episodes(BATCH, rng); n = bank[torch.tensor(rng.choice(len(bank), BATCH, replace=False))]
        m, mw, mc = (float(rng.choice(EF.MS)) for _ in range(3))
        loss = dream(net.part(), pf, torch.tensor(d), torch.tensor(c), n, m, mw, mc, rng)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 25 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'steady s{SEED} step {step} m {m} loss {loss.item():.5f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); torch.save(p, f'{HERE}/runs/steady{SUF}_s{SEED}.pt')
    json.dump(dict(seed=SEED, steps=STEPS, batch=BATCH, lam=LAM, hist=hist, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/steady_school{SUF}_s{SEED}.json', 'w'), indent=1)


# ------------------------------------------------------------------ the real drum
class Hand:
    """scaffold reference: fed x = -r, y <- y + (a r - y) / tau, command y (a leaky integrator of the world flow estimate; a positive r
    is cancelled by a positive command because the eye reports a left turn as a rightward slide: the half turn the cells carry)"""
    def __init__(self, a, tau, B): self.a, self.tau, self.y = a, tau, np.zeros(B, np.float32)

    def __call__(self, x): self.y = self.y + (-self.a * np.asarray(x) - self.y) / self.tau; return torch.tensor(np.clip(self.y, -1, 1) * EF.UIN)


@torch.no_grad()
def board(reflex, pf, d, c, eye='s1', em=2.0, cm=2.0, seed=12, hand=None, mirror=False):
    """reflex: a part (S or G) or None; hand=(a, tau) uses the scaffold. Returns slide V, own turn W, command U [B, T]"""
    B = d.shape[0]; rng = np.random.default_rng(seed); D = DR.Drum(B, 12, em, eye, rng); Fc = Strip(pf, cm, rng, B)
    R = Hand(*hand, B) if hand else (Strip(reflex, cm, rng, B) if reflex is not None else None)
    u = np.zeros(B, np.float32); V, W, U = [], [], []
    for t in range(T):
        f, v, w = D.step(u, d[:, t]); f = -f if mirror else f; p = Fc(torch.tensor(u)).numpy(); r = f - p
        refl = np.zeros(B) if R is None else torch.clamp(R(torch.tensor(-r, dtype=torch.float32)) / EF.UIN, -1, 1).numpy()
        u = np.clip(c[:, t] + refl, -1, 1).astype(np.float32); V.append(v); W.append(w); U.append(u)
    return np.stack(V, 1), np.stack(W, 1), np.stack(U, 1)


def score(V, W, d, c, W0):
    import steady_diag as SD
    on = np.broadcast_to((np.arange(T)[None] >= 20) & (np.arange(T)[None] < 150), d.shape)
    s = dict(slip=float(np.abs(V)[on].mean() / np.abs(d)[on].mean()))
    s.update({k: v for k, v in SD.split(V, d).items() if k in ('transient_ratio', 'settled_ratio', 'settled_signed_ratio')})
    s['kept'] = float(np.abs(W[:, 150:].sum(1)).sum() / max(1e-9, np.abs(W0[:, 150:].sum(1)).sum()))
    return s


def wobble(reflex, pf, B, eye='s1', em=2.0, cm=2.0, hand=None, seed=21):
    z = np.zeros((B, T), np.float32); V, W, U = board(reflex, pf, z, z, eye, em, cm, seed, hand); return float(np.abs(W[:, 20:]).mean())


def hand_tune():
    pf = torch.load(f'{HERE}/runs/eff_fwd{ESUF}_s1.pt'); rng = np.random.default_rng(31); d, c = episodes(32, rng); res = []
    _, W0, _ = board(None, pf, np.zeros_like(d), c)
    for a in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        for tau in (1.0, 3.0, 6.0, 10.0, 20.0):
            V, W, U = board(None, pf, d, c, hand=(a, tau)); s = score(V, W, d, c, W0); s['wobble'] = wobble(None, pf, 32, hand=(a, tau))
            s['cost'] = s['slip'] + s['wobble'] / 0.123 + abs(1 - s['kept']); s.update(a=a, tau=tau); res.append(s)
            print({k: round(v, 3) for k, v in s.items()}, flush=True)
    best_cost = min(res, key=lambda s: s['cost']); best = min([s for s in res if 0.85 <= s['kept'] <= 1.2] or res, key=lambda s: s['slip']); print('best', best)
    json.dump(dict(grid=res, best=best, best_cost=best_cost, note='dev episodes rng 31, F seed 1, eye s1 2x; best = least slip with kept in 0.85-1.2 (best_cost, slip + wobble/drum speed + |1 - kept|, picked the weakest gain)'),
              open(f'{HERE}/results/steady_hand{SUF}.json', 'w'), indent=1)


def test():
    pf = torch.load(f'{HERE}/runs/eff_fwd{ESUF}_s{SEED}.pt'); pg = torch.load(f'{HERE}/runs/eff_inv{ESUF}_s{SEED}.pt'); ps = torch.load(f'{HERE}/runs/steady{SUF}_s{SEED}.pt')
    hb = json.load(open(f'{HERE}/results/steady_hand{SUF}.json'))['best']; hand = (hb['a'], hb['tau']); res = {}; t0 = time.time()
    for eye, em in (('s1', 2.0), ('s1', 1.0), ('s1', 3.0), ('s5', 2.0)):
        rng = np.random.default_rng(5150 + int(em) + int(eye[1:])); d, c = episodes(48, rng)
        _, W0, _ = board(None, pf, np.zeros_like(d), c, eye, em)
        for cm in ((0.5, 1.0, 2.0, 3.0) if (eye, em) == ('s1', 2.0) else (2.0,)):
            for name, refl, hd in (('none', None, None), ('G', pg, None), ('S', ps, None), ('hand', None, hand)):
                if name in ('none', 'hand') and cm != 2.0: continue
                V, W, U = board(refl, pf, d, c, eye, em, cm, hand=hd); s = score(V, W, d, c, W0)
                s['wobble'] = wobble(refl, pf, 48, eye, em, cm, hand=hd) if name != 'none' else 0.0
                if name in ('G', 'S'): s['mirror_spin'] = float(np.abs(board(refl, pf, d, np.zeros_like(c), eye, em, cm, mirror=True)[1][:, 20:150]).mean())
                key = f'eye{eye}_m{em:g}_cell{cm:g}_{name}'; res[key] = s; print(key, {k: round(v, 3) for k, v in s.items()}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump(dict(seed=SEED, hand=hand, results=res), open(f'{HERE}/results/steady_test{SUF}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    dict(school=school, hand=hand_tune, test=test)[JOB]()
