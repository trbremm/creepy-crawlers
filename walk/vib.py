"""Sound through the floor: the legs sense it, the central brain decides (owner, LOG 2026-12-02).
  SEED=1 python vib.py
The legs do nothing with the sound themselves. Each foot is a sensor; the six signals go up to one brain, which gives the turn command.
World: a thumper 25-35 m away at a random bearing gives a short thump every 0.5 s. The thump travels through the ground as a ring
at WAVE (15 m/s) and fades with distance (1 / (1 + d / 5 m)). Task here: find the thumper (score = metres gained towards it).
What a foot feels each step:
  - the thump, at the moment the ring passes under it, and only while that foot is ON THE GROUND. The body is about 2.6 m wide
    foot to foot, so the ring reaches the near feet up to 0.17 s (8 steps) before the far feet: direction is in the ORDER of arrival,
    and only weakly in the loudness;
  - its own footfall: a thump of OWN (0.5) at the step it lands (the creature's own noise);
  - conduction (owner: "the belly should also sense, or at least distribute the sound"): every leg also gets COND (0.2) times the
    mean of what the other feet feel, through the body.
  The belly is a seventh sensor: it hears the ring (twice as strongly, no direction) only when the belly rests on the ground.
The brain also gets each foot's on-the-ground flag (it knows its own steps), so it can learn to discount its own noise.
Brain: 13 inputs (6 foot signals, 6 ground flags, belly) -> H (10) recurrent units, half quick, half slow (30% per step) -> turn command.
Body while training: the dot, with six imagined feet at the crawler's foot positions, stepping as two tripods at a rate (4-7 Hz)
and duty (0.3-0.8; the real legs have feet down 71% of the time) drawn per episode. Transplant test: the real legs (frozen `legg` rule), real feet, real ground contact.
Env: KIND (rnn | footvol, see FootVol), SEED, GENS (200), POP (64), K (4), H (10), STEPS (300 = 6 s), TAG.
Outputs runs/vib_<seed><tag>.npz, results/vib_<seed><tag>.json (KIND=footvol: vib_footvol_<seed><tag>).
Tests (dot, 100 worlds): as trained; arrival order removed (ring arrives everywhere at once); loudness difference removed;
own footfalls silent; own footfalls 3 times louder; ground flags hidden; conduction off; straight walker; and on three sets of legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from brain import CMD, YAW, SPD, TAU
from crawl_target import LegGain
E = os.environ.get
DT, NI, WAVE, PERIOD, OWN, COND = crawl.DT, 13, 15.0, 0.5, float(E('VOWN', '0.5')), 0.2
VTRACE = float(E('VTRACE', '0'))   # > 0: each foot's signal is replaced by a fading trace of it (time constant VTRACE s), so a foot hit later reads higher than one hit earlier: arrival order becomes a difference the brain can read at one moment (LOG 2026-12-03 04:10)
VLAG = int(E('VLAG', '0'))   # 1: a hand-built 'lag organ' (LOG 2026-12-03 04:30). For every thump it notes, per foot, how many steps after the FIRST foot it felt the ring
# (own footfalls cancelled), and once the ring has passed (0.24 s) it holds these six lags (0 = first, 1 = 9 steps later, 0.5 = that foot was in the air)
# as the six foot inputs until the next thump. The brain then sees the arrival order as six steady numbers.
VDUTY = E('VDUTY', '')   # VDUTY=1: on the dot all six feet stay on the ground (easy version: no missed thumps, and with VOWN=0 no own noise)
_c = crawl.Crawler(6); FEET0 = _c.feet().copy(); TRIPOD = np.array([0, 1, 1, 0, 0, 1])      # resting foot positions (body frame); two alternating tripods


class Brain:
    def __init__(self, H=10): self.H = H; self.n = H * (NI + H + 1) + H + 1; self.alpha = np.where(np.arange(H) < H // 2, 1.0, 0.3)

    def init(self, rng): H = self.H; return np.concatenate([rng.standard_normal(H * NI) * 0.5, rng.standard_normal(H * H) * 0.3, np.zeros(H), rng.standard_normal(H) * 0.5, [0.0]])

    def unpack(self, th): H = self.H; i = H * NI; j = i + H * H; return th[:i].reshape(H, NI), th[i:j].reshape(H, H), th[j:j + H], th[j + H:j + 2 * H], th[-1]

    def step(self, P, h, sig, g, bl, ft):
        """One brain step. sig, g: per-foot signal and on-the-ground flag (any number of feet); bl: belly; ft: foot positions (body frame)."""
        W, U, b, v, c0 = P
        if len(sig) != 6: idx = np.linspace(0, len(sig) - 2, 3).round().astype(int) // 2 * 2; idx = np.stack([idx, idx + 1], 1).ravel(); sig, g = sig[idx], g[idx]     # more legs: the brain listens to the front, middle and back pairs
        x = np.concatenate([sig, g.astype(float), [bl]]); h = (1 - self.alpha) * h + self.alpha * np.tanh(W @ x + U @ h + b)
        return h, float(np.tanh(v @ h + c0)), x


FI, FK, FPOS = 7, 4, 1.5      # foot cell inputs, foot cell units, metres per unit of foot position


class FootVol:
    """KIND=footvol: the project thread's two-stage foot volume (walk/vibe.py `vol2`, LOG 2026-12-02 09:15) on this world.
    Every foot runs the SAME small cell (FK tanh units) on [signal, on-the-ground flag, x, y, signal*x, signal*y, 1], with
    x, y its own position on the body (body frame, / FPOS). The cell outputs are pooled over feet (mean x 6, so a 6-leg body
    gives the plain sum) and go up to a central recurrent stage like Brain's (H units, half quick, half slow), together with
    the belly; the central stage gives the turn. The feet stay sensors with a local weighting; the central brain decides.
    Works unchanged for any number of legs (no front/middle/back subsampling): every real foot reports.
    In vibe.py the position-weighted inputs (signal*x, signal*y) and the central stage were both needed (caught 5-18% vs 19-29%
    without the products and 29-40% without a central stage). Here direction is mostly in arrival ORDER, which a feed-forward
    foot cell cannot see on its own; the pooled signal*x, signal*y over time can, through the central stage's memory."""
    def __init__(self, H=10):
        self.H = H; self.alpha = np.where(np.arange(H) < H // 2, 1.0, 0.3); self.nc = FK + 1
        self.n = FK * FI + H * (self.nc + H + 1) + H + 1

    def init(self, rng):
        H = self.H
        return np.concatenate([rng.standard_normal(FK * FI) / np.sqrt(FI), rng.standard_normal(H * self.nc) * 0.5, rng.standard_normal(H * H) * 0.3, np.zeros(H), rng.standard_normal(H) * 0.5, [0.0]])

    def unpack(self, th):
        H, i = self.H, FK * FI; j = i + H * self.nc; k = j + H * H
        return th[:i].reshape(FK, FI), th[i:j].reshape(H, self.nc), th[j:k].reshape(H, H), th[k:k + H], th[k + H:k + 2 * H], th[-1]

    def step(self, P, h, sig, g, bl, ft):
        Wf, W, U, b, v, c0 = P; X, Y = ft[:, 0] / FPOS, ft[:, 1] / FPOS
        f = np.stack([sig, g.astype(float), X, Y, sig * X, sig * Y, np.ones(len(sig))], 1)          # (feet, FI)
        pooled = np.tanh(f @ Wf.T).mean(0) * 6                                                      # (FK,)
        x = np.concatenate([pooled, [bl]]); h = (1 - self.alpha) * h + self.alpha * np.tanh(W @ x + U @ h + b)
        return h, float(np.tanh(v @ h + c0)), np.concatenate([sig, g.astype(float), [bl]])


def make(kind, H=10): return dict(rnn=Brain, footvol=FootVol)[kind](H)


def ring(S, phase, t, P, order=True, loud=True, centre=None):
    """Thump felt at points P (k, 2) at time t: loudness if the ring of some thump is passing (within one time step), else 0."""
    d = np.hypot(P[:, 0] - S[0], P[:, 1] - S[1]); dc = float(np.hypot(*(centre - S))); dd = d if order else np.full(len(P), dc)
    k = np.floor((t - dd / WAVE - phase) / PERIOD); on = (t - dd / WAVE - phase - k * PERIOD) < DT
    return on / (1 + (d if loud else dc) / 5.0)


def run(brain, theta, seed, body='dot', legs=None, n_legs=6, steps=300, policy='brain', order=True, loud=True, own=OWN, flags=True, cond=COND, record=False, cone=np.pi):
    rng = np.random.default_rng(int(seed) + 31); a = rng.uniform(-cone, cone); D0 = rng.uniform(25, 35); S = D0 * np.array([np.cos(a), np.sin(a)]); phase = rng.uniform(0, PERIOD)
    freq, duty, ph0 = rng.uniform(4, 7), rng.uniform(0.3, 0.8), rng.uniform(0, 1)
    if VDUTY: duty = float(VDUTY)
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    P = brain.unpack(theta); h = np.zeros(brain.H); pos, th, c, u, belly, tr = np.zeros(2), 0.0, 0.0, 0.0, False, []; prev = None; trace = None; lag, t_first, hits = np.full(6, 0.5), None, None
    for t in range(steps):
        tt = t * DT; cs, sn = np.cos(th), np.sin(th); R = np.array([[cs, -sn], [sn, cs]])
        if body == 'dot': ft = FEET0; g = ((tt * freq + ph0 + 0.5 * TRIPOD) % 1.0) < duty
        else: ft = env.feet(); g = env.grip() > 0.5
        n = len(g); prev = g if prev is None else prev; ext = ring(S, phase, tt, pos + ft @ R.T, order, loud, pos) * g; sig = ext + own * (g & ~prev); prev = g.copy()
        sig = sig + cond * (sig.sum() - sig) / (n - 1); bl = 2.0 * float(ring(S, phase, tt, pos[None, :], order, loud, pos)[0]) * belly
        if VTRACE:      # the trace is built from the ground signal with the creature's own footfalls cancelled (it knows when it steps: an efference copy)
            ext = ext + cond * (ext.sum() - ext) / (n - 1); trace = ext.copy() if trace is None else np.maximum(ext, trace * (1 - DT / VTRACE)); sig = trace
        if VLAG:
            hx = ext > 0
            if t_first is None and hx.any(): t_first, hits = t, np.full(n, -1)
            if t_first is not None:
                hits = np.where((hits < 0) & hx, t - t_first, hits)
                if t - t_first >= 12: lag = np.where(hits >= 0, np.minimum(hits, 9) / 9.0, 0.5); t_first = None
            if len(lag) != n: lag = np.full(n, 0.5)
            sig = lag
        h, u, x = brain.step(P, h, sig, g if flags else np.zeros(n, bool), bl, ft)
        u = u if policy == 'brain' else 0.0
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; pos = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th, belly = env.pos, env.th, bool(info['belly'])
        if record: tr.append((pos.copy(), th, u, x.copy()) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
    out = dict(gain=float(D0 - np.hypot(*(S - pos))))
    if record: out.update(trace=tr, source=S, phase=phase, env=env if body == 'legs' else None)
    return out


def test(brain, theta, seeds=range(200_000, 200_100), **kw):
    g = np.array([run(brain, theta, s, **kw)['gain'] for s in seeds]); return dict(gain=float(g.mean()), sem=float(g.std() / np.sqrt(len(g))), n=len(g))


def main():
    seed, gens, pop, K, H, steps, tag = int(E('SEED', '1')), int(E('GENS', '200')), int(E('POP', '64')), int(E('K', '4')), int(E('H', '10')), int(E('STEPS', '300')), E('TAG', '')
    kind = E('KIND', 'rnn'); sigma, lr = 0.1, 0.05; brain = make(kind, H); rng = np.random.default_rng(seed + 1900); theta = brain.init(rng); n = brain.n
    name = f'vib_{seed}{tag}' if kind == 'rnn' else f'vib_{kind}_{seed}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(kind=kind, vlag=VLAG, vtrace=VTRACE, vduty=VDUTY, curr=int(E('CURR', '0')), seed=seed, gens=gens, pop=pop, K=K, H=H, steps=steps, nparams=n, wave=WAVE, period=PERIOD, own=OWN, cond=COND); print(json.dumps(cfg), flush=True)
    CURR = int(E('CURR', '0')); cone_of = lambda gen: np.pi if not CURR else np.deg2rad(min(180.0, 45 + 135 * gen / (0.6 * gens)))   # CURR=1: things first appear within 45 degrees of straight ahead, widening to all round by 60% of training (against the 'spin on the spot' trap)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(brain, theta, seeds=range(100_000, 100_030), steps=steps); hist.append(dict(gen=gen, **s)); print(f"gen {gen:4d}  dot: gain {s['gain']:6.2f} m  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([run(brain, th, gseed + j, steps=steps, cone=cone_of(gen))['gain'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, H=H, kind=kind)
    kw = dict(steps=steps); out = dict(dot=test(brain, theta, **kw), dot_no_arrival_order=test(brain, theta, order=False, **kw), dot_no_loudness_difference=test(brain, theta, loud=False, **kw),
                                       dot_neither=test(brain, theta, order=False, loud=False, **kw), dot_own_steps_silent=test(brain, theta, own=0.0, **kw), dot_own_steps_3x=test(brain, theta, own=3 * OWN, **kw),
                                       dot_ground_flags_hidden=test(brain, theta, flags=False, **kw), dot_no_conduction=test(brain, theta, cond=0.0, **kw), dot_straight=test(brain, theta, policy='straight', **kw))
    for ls in (1, 2, 3):
        legs = np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta']; out[f'legs{ls}'] = test(brain, theta, seeds=range(200_000, 200_030), body='legs', legs=legs, **kw)
    out['legs3_straight'] = test(brain, theta, seeds=range(200_000, 200_030), body='legs', legs=legs, policy='straight', **kw)
    out['legs3_12legs'] = test(brain, theta, seeds=range(200_000, 200_015), body='legs', legs=legs, n_legs=12, **kw)
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['gain']:.1f} m" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
