"""A narrow spine between brain and legs, with up and down traffic (owner: "bandwidth sharing of real spines? Up and down modes", LOG 2026-12-04).
  SPINE=shared ENC=hand SEED=1 python spine.py
Task: find a thumper 25-35 m away (vib.py's floor ring: a thump every 0.5 s, spreading at 15 m/s), 12 s, score = metres gained.
The creature can only know the thumper through its feet, and its own footfalls are LOUD (OWN = 1.0, louder than any thump that far
away) and are NOT cancelled. Standing still, all six feet are down and silent: every thump is heard cleanly. So listening pays
best when standing, and walking is needed to get anywhere.
Body: the dot with six imagined feet (two tripods). Two down numbers move it: turn in [-1, 1] and drive in [0, 1]; speed and turn
rate scale with drive, and the feet step at a rate that scales with drive (below 0.1 the creature stands, all feet down).
Up: a spine encoder sitting at the legs turns the six foot signals (+ six ground flags) into 2 numbers.
  ENC=hand     the lag organ of vib.py, fed with the RAW foot signals (own steps included), reduced to 2 numbers:
               left-minus-right lag and front-minus-back lag, held until the next thump. Clean when standing, garbage when walking.
  ENC=learned  a small recurrent net at the legs (12 -> 8 units -> 2), trained together with the brain.
  ENC=footvol  the shared foot cell of vib.py's KIND=footvol (combined branch, LOG 2026-12-03 ~08:30): every foot runs the SAME
               small cell (4 tanh units) on [signal, ground flag, x, y, signal*x, signal*y, 1] with x, y its place on the body;
               the cells are pooled over feet (mean x 6) and a small recurrent stage at the legs (8 units, same leak as
               `learned`) turns the pooled features into the 2 up numbers. Trained together with the brain; 150 numbers
               (`learned`: 186). Question: does a position-aware shared foot cell read the order better than a plain net?
The brain (10 recurrent units, half quick, half slow) gets the up lines and a mode flag, and gives turn, drive and mode.
  SPINE=wide    2 lines down and 2 lines up, all the time (ceiling)
  SPINE=deaf    2 lines down, nothing up (floor: it can only wander)
  SPINE=fixed   the same total of 2 lines, split: 1 down (turn; drive fixed at 1, always walking) and 1 up (the first summary number)
  SPINE=shared  2 lines that the brain switches: MOVE mode, both lines carry turn and drive down (and nothing comes up);
                LISTEN mode, both lines carry the 2 summary numbers up, and the legs keep the last command they got.
Question: with the shared spine, does the creature learn to stop and listen, walking and hearing in turns?
Environmental noise (owner, LOG 2026-12-04), level L: RAIN, drops hitting the ground at random places within 20 m (1.5 L drops per
second, size 0.3-1), each sending its own ring through the ground to the feet; and a DECOY thumper elsewhere (size 0.15 L, every 0.73 s). NOISECUR (default 1): each training episode draws L from U(0, Lmax), Lmax rising from 0
to NOISEMAX (default 1; the first 6 hand runs used 3) over the first 60% of generations. One clean thump is then not enough: listening over several beats should pay.
Training: ES, POP (48), K (3), GENS (150); things start in front and widen to all round (CURR). Tests: 100 worlds; with the up lines
silenced; with own footsteps silent; share of time in LISTEN mode, and how often it is standing when it listens.
Outputs runs/spine_<spine>_<enc>_<seed>.npz, results/spine_<spine>_<enc>_<seed>.json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, vib as V
from brain import CMD, YAW, SPD, TAU
E = os.environ.get
DT, OWN = crawl.DT, float(E('OWN', '1.0'))
NCUR, NMAX = int(E('NOISECUR', '1')), float(E('NOISEMAX', '1'))   # default lowered 3 -> 1 (LOG 2026-12-04 10:20: at L 2 even a hand stop-listen-walk policy gains nothing); files get _nmax<L> unless 3
SP, ENC = E('SPINE', 'shared'), E('ENC', 'hand')
FK, FI = 4, 7                                                         # footvol: foot cell units, inputs per foot
NE = {'learned': 8 * (12 + 8 + 1) + 2 * 8 + 2, 'footvol': FK * FI + 8 * (FK + 8 + 1) + 2 * 8 + 2}.get(ENC, 0)   # encoder numbers
NB = 10 * (3 + 10 + 1) + 3 * 10 + 3                                   # brain numbers
ALPHA_B = np.where(np.arange(10) < 5, 1.0, 0.3)
FRONT, BACK, LEFT = np.array([0, 1]), np.array([4, 5]), V._c.side > 0
FX, FY = V.FEET0[:, 0] / V.FPOS, V.FEET0[:, 1] / V.FPOS                 # footvol: foot positions on the body


def run(theta, seed, steps=600, cone=np.pi, mute_up=False, own=OWN, policy='brain', record=False, noise=0.0):
    rng = np.random.default_rng(int(seed) + 31); a = rng.uniform(-cone, cone); D0 = rng.uniform(25, 35); S = D0 * np.array([np.cos(a), np.sin(a)]); phase = rng.uniform(0, V.PERIOD)
    freq, duty, ph0 = rng.uniform(4, 7), rng.uniform(0.3, 0.8), rng.uniform(0, 1)
    nrng = np.random.default_rng(int(seed) + 991); a2 = rng.uniform(-np.pi, np.pi); S2 = rng.uniform(15, 40) * np.array([np.cos(a2), np.sin(a2)]); ph2 = rng.uniform(0, 0.73); drops = []
    tb = theta[NE:]; Wb, Ub, bb, vb, cb = tb[:30].reshape(10, 3), tb[30:130].reshape(10, 10), tb[130:140], tb[140:170].reshape(3, 10), tb[170:173]; hb = np.zeros(10)
    if ENC == 'learned': te = theta[:NE]; We, Ue, be, ve, ce = te[:96].reshape(8, 12), te[96:160].reshape(8, 8), te[160:168], te[168:184].reshape(2, 8), te[184:186]; he = np.zeros(8)
    if ENC == 'footvol':
        te = theta[:NE]; i = FK * FI; Wf = te[:i].reshape(FK, FI); We, Ue, be, ve, ce = te[i:i + 32].reshape(8, FK), te[i + 32:i + 96].reshape(8, 8), te[i + 96:i + 104], te[i + 104:i + 120].reshape(2, 8), te[i + 120:i + 122]; he = np.zeros(8)
    pos, th, c, ph, prev = np.zeros(2), 0.0, 0.0, 0.0, np.ones(6, bool); turn, drive, mode = 0.0, 1.0, 0; up = np.zeros(2); lag, t_first, hits = np.zeros(2), None, None
    listen_n = listen_still = 0; tr = []
    for t in range(steps):
        tt = t * DT; cs, sn = np.cos(th), np.sin(th); R = np.array([[cs, -sn], [sn, cs]])
        ph += freq * drive * DT if drive >= 0.1 else 0.0; g = ((ph + ph0 + 0.5 * V.TRIPOD) % 1.0) < duty if drive >= 0.1 else np.ones(6, bool)
        sig = V.ring(S, phase, tt, pos + V.FEET0 @ R.T, True, True, pos) * g + own * (g & ~prev); prev = g.copy()
        if noise:
            per, V.PERIOD = V.PERIOD, 0.73; dec = V.ring(S2, ph2, tt, pos + V.FEET0 @ R.T, True, True, pos) * g * 0.15 * noise; V.PERIOD = per
            if nrng.uniform() < 1.5 * noise * DT: a3 = nrng.uniform(0, 2 * np.pi); drops.append((pos + nrng.uniform(0, 20) * np.array([np.cos(a3), np.sin(a3)]), tt, nrng.uniform(0.3, 1.0)))
            drops = [q for q in drops if tt - q[1] < 2.0]; F = pos + V.FEET0 @ R.T
            for q, t0d, amp in drops:
                dd = np.hypot(F[:, 0] - q[0], F[:, 1] - q[1]); hit = (tt - t0d - dd / V.WAVE >= 0) & (tt - t0d - dd / V.WAVE < DT); sig = sig + hit * g * amp / (1 + dd / 5.0)
            sig = sig + dec
        if ENC == 'hand':
            hx = sig > 0
            if t_first is None and hx.any(): t_first, hits = t, np.full(6, -1)
            if t_first is not None:
                hits = np.where((hits < 0) & hx, t - t_first, hits)
                if t - t_first >= 12:
                    L = np.where(hits >= 0, np.minimum(hits, 9) / 9.0, 0.5); lag = np.array([L[LEFT].mean() - L[~LEFT].mean(), L[FRONT].mean() - L[BACK].mean()]) * 2; t_first = None
            up = lag
        elif ENC == 'footvol':
            f = np.stack([sig, g.astype(float), FX, FY, sig * FX, sig * FY, np.ones(6)], 1); pooled = np.tanh(f @ Wf.T).mean(0) * 6
            he = 0.5 * he + 0.5 * np.tanh(We @ pooled + Ue @ he + be); up = np.tanh(ve @ he + ce)
        else:
            he = 0.5 * he + 0.5 * np.tanh(We @ np.concatenate([sig, g.astype(float)]) + Ue @ he + be); up = np.tanh(ve @ he + ce)
        recv = up if (SP == 'wide' or SP == 'fixed' or (SP == 'shared' and mode == 1)) else np.zeros(2)
        if SP == 'fixed': recv = np.array([up[0], 0.0])
        if mute_up: recv = recv * 0
        hb = (1 - ALPHA_B) * hb + ALPHA_B * np.tanh(Wb @ np.array([recv[0], recv[1], float(mode)]) + Ub @ hb + bb); o = vb @ hb + cb
        if policy == 'straight': o = np.array([0.0, 10.0, -10.0])
        if policy.startswith('hand'):   # LOG 2026-12-04 10:20: hand-written check 'hand+' / 'hand-' (turn sign): stand 1 s reading the encoder, then walk 1 s steering by what it held
            sgn = -1.0 if policy.endswith('-') else 1.0
            if tt % 2.0 < 1.0: turn, drive, mode, held = 0.0, 0.0, 1, up.copy()
            else: turn, drive, mode = float(np.clip(sgn * 3 * held[0] + (sgn if held[1] > 0.3 else 0.0), -1, 1)), 1.0, 0
        else:
            new_mode = int(o[2] > 0) if SP == 'shared' else 0
            if new_mode == 0: turn, drive = float(np.tanh(o[0])), (1.0 if SP == 'fixed' else float(1 / (1 + np.exp(-o[1]))))
            mode = new_mode
        if mode == 1: listen_n += 1; listen_still += drive < 0.1
        c += (turn - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * drive * DT; pos = pos + np.interp(ac, CMD, SPD) * drive * DT * np.array([np.cos(th), np.sin(th)])
        if record: tr.append((pos.copy(), th, turn, drive, mode, recv.copy(), sig.copy(), g.copy()))
    out = dict(gain=float(D0 - np.hypot(*(S - pos))), listen=listen_n / steps, listen_still=listen_still / max(listen_n, 1))
    if record: out.update(trace=tr, source=S, phase=phase)
    return out


def test(theta, seeds=range(200_000, 200_100), **kw):
    r = [run(theta, s, **kw) for s in seeds]; g = np.array([q['gain'] for q in r])
    return dict(gain=float(g.mean()), sem=float(g.std() / np.sqrt(len(g))), listen=float(np.mean([q['listen'] for q in r])), listen_still=float(np.mean([q['listen_still'] for q in r])), n=len(r))


def main():
    seed, gens, pop, K = int(E('SEED', '1')), int(E('GENS', '150')), int(E('POP', '48')), int(E('K', '3')); name = f'spine_{SP}_{ENC}_{seed}' + ('' if NMAX == 3 else f'_nmax{NMAX:g}')
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    rng = np.random.default_rng(seed + 3300); n = NE + NB; theta = rng.standard_normal(n) * 0.3; sigma, lr = 0.1, 0.05
    cfg = dict(noise_kind='environment: rain and a decoy thumper', noisecur=NCUR, noisemax=NMAX, spine=SP, enc=ENC, seed=seed, gens=gens, pop=pop, K=K, own=OWN, nparams=n); print(json.dumps(cfg), flush=True)
    cone_of = lambda gen: np.deg2rad(min(180.0, 45 + 135 * gen / (0.6 * gens))); m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, seeds=range(100_000, 100_030)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  gain {s['gain']:6.2f} m  listening {s['listen']:4.0%} of the time, standing while listening {s['listen_still']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        lev = np.random.default_rng(gseed + 3).uniform(0, NMAX * min(1.0, gen / (0.6 * gens)), K) if NCUR else np.zeros(K)
        F = np.array([np.mean([run(th, gseed + j, cone=cone_of(gen), noise=lev[j])['gain'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta)
    out = dict(test=test(theta), up_silenced=test(theta, mute_up=True), own_steps_silent=test(theta, own=0.0), straight=test(theta, policy='straight'), **{f'noise_{L}': test(theta, noise=float(L)) for L in (1, 2, 4)})
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['gain']:.1f} m (listening {q['listen']:.0%}, standing while listening {q['listen_still']:.0%})" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
