"""Speed school: keep your distance to a leader that changes speed (owner: "a foundational school to change speed of walking
(to decide to slow down or not) ... keep a distance to a moving target that changes speed", LOG 2026-12-04).
  python speedschool.py table          measure the legs once -> runs/legr3_drive_table.npz
  SEED=1 python speedschool.py         train one brain
The motor language is that of the spinning legs (`legr3`, runs/rev_legr3_6_1_ft_spin.npz): a drive for the left legs and one for
the right legs, each in [-1, 1]. Measured on the legs with both drives equal: -1 -> -5.0 m/s (backwards), 0.25 -> standing,
+1 -> +5.2 m/s; turning comes from unequal drives. The DOT used for training is calibrated on a table of (left, right) drive
pairs -> (forward speed, turn rate) measured on those legs, with a 0.3 s lag, so the brain can be moved to the legs unchanged.
World: a LEADER (a moth-like target) walks ahead. The creature should stay D = 5 m from it. The leader's speed is redrawn every
1.5-4 s from {0 (stop), 0.5, 1.5, 2.5, 4} m/s, and its heading wanders (graded: straight at first, turning later). 12 s episodes.
Score = - mean |distance - 5| (m) - 2 x share of time closer than 2 m (bumping into it).
Senses (4): two eyes on the leader (45 degrees left / right, (1 + cos) / 2), its nearness exp(-d / 10), and the creature's own
forward speed / 5 (a leg sense of pace). Brain: 4 -> 6 tanh -> 2 drives (tanh), 44 numbers. No memory.
Graded (CURR, default 1): first 30% of generations the leader walks straight with rare speed changes; by 60% it turns as well
(heading drift up to 0.6 rad/s) and changes speed as often as in the tests.
Tests (100 worlds each; on the legs 30): changing speed (the training kind); the leader held at 0 / 1.5 / 4 m/s; sudden stop from
4 m/s; controls: a fixed-pace walker (best constant drive, chosen on the test worlds) and the brain with its own-speed sense cut;
does it slow down? correlation between the leader's speed and its own speed; then the same brain on the legs.
Env: SEED, GENS (150), POP (64), K (4), CURR (1). Outputs runs/speed_<seed>.npz, results/speed_<seed>.json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_reverse import LegRev3
E = os.environ.get
DT, D0, TAU = crawl.DT, 5.0, 0.3
ENERGY = float(E('ENERGY', '0'))   # LOG 2026-12-04 14:40 (owner: energy demand, tied to nature's laws): cost ENERGY * |speed| / 5 m/s per step, in metres of distance error.
# Linear in speed = a constant cost of transport per metre, as measured in running animals (Taylor, Heglund & Maloiy 1982; arthropods fall on the same line).
# The resting cost (Kleiber, M^0.75) is the same for every candidate in a school and is left out of the score. (First version, never run: (speed/5)^2.)
FACE = float(E('FACE', '0'))   # LOG 2026-12-04 13:50: cost (in m) for not having the leader in front, FACE * (1 - cos bearing) / 2 per step; v1 runs had 0 and learned to orbit
EYES = np.deg2rad([45.0, -45.0]); NI, H = 4, 6; NP = NI * H + H + 2 * H + 2
GRID = np.array([-1.0, -0.5, 0.0, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0])
MOTOR = f'{HERE}/runs/rev_legr3_6_1_ft_spin.npz'; TABLE = f'{HERE}/runs/legr3_drive_table.npz'
SPEEDS = np.array([0.0, 0.5, 1.5, 2.5, 4.0])


def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi


def make_table(seeds=3, steps=250, skip=50):
    th = np.load(MOTOR)['theta']; V = np.zeros((len(GRID), len(GRID))); W = np.zeros_like(V)
    for i, dl in enumerate(GRID):
        for j, dr in enumerate(GRID):
            v, w = [], []
            for s in range(seeds):
                env = crawl.Crawler(6); leg, bd = env.reset(2000 + s); c = LegRev3(); c.reset(th, np.random.default_rng(s), env)
                fw = tw = 0.0
                for t in range(steps):
                    p0, h0 = env.pos.copy(), float(env.th); leg, bd, info = env.step(c.act(leg, bd, 0.0, (float(dl), float(dr))))
                    if t >= skip: d = env.pos - p0; fw += d[0] * np.cos(h0) + d[1] * np.sin(h0); tw += wrap(env.th - h0)   # step by step, so spinning is not wrapped away
                T = (steps - skip) * DT; v.append(fw / T); w.append(tw / T)
            V[i, j], W[i, j] = np.mean(v), np.mean(w)
        print(f'left drive {dl:+.2f}: speed ' + ' '.join(f'{x:+.1f}' for x in V[i]) + ' | turn ' + ' '.join(f'{x:+.1f}' for x in W[i]), flush=True)
    np.savez(TABLE, grid=GRID, speed=V, turn=W); return V, W


_TB = {}


def table():
    if not _TB: z = np.load(TABLE); _TB.update(speed=z['speed'], turn=z['turn'])
    return _TB


def bilin(Z, a, b):
    i = int(np.clip(np.searchsorted(GRID, a) - 1, 0, len(GRID) - 2)); j = int(np.clip(np.searchsorted(GRID, b) - 1, 0, len(GRID) - 2))
    fa = np.clip((a - GRID[i]) / (GRID[i + 1] - GRID[i]), 0, 1); fb = np.clip((b - GRID[j]) / (GRID[j + 1] - GRID[j]), 0, 1)
    return (1 - fa) * (1 - fb) * Z[i, j] + fa * (1 - fb) * Z[i + 1, j] + (1 - fa) * fb * Z[i, j + 1] + fa * fb * Z[i + 1, j + 1]


def brain(th, x):
    h = np.tanh(th[:NI * H].reshape(H, NI) @ x + th[NI * H:NI * H + H]); o = th[NI * H + H:]
    return np.tanh(o[:2 * H].reshape(2, H) @ h + o[2 * H:])


def senses(pos, th, L, v):
    d = L - pos; dist = float(np.hypot(*d)); b = np.arctan2(d[1], d[0]) - th
    return np.array([*((1 + np.cos(b - EYES)) / 2), np.exp(-dist / 10), v / 5]), dist


def run(theta, seed, body='dot', steps=600, stage=1.0, hold=None, stop=False, policy='brain', const=0.5, cut_speed=False, record=False):
    """stage in [0, 1]: how hard the leader is (graded training). hold: leader speed fixed. stop: leader at 4 m/s, stops dead at 4 s."""
    rng = np.random.default_rng(int(seed) + 61); Tb = table() if body == 'dot' else None
    if body == 'legs':
        env = crawl.Crawler(6); leg, bd = env.reset(int(seed)); ctrl = LegRev3(); ctrl.reset(np.load(MOTOR)['theta'], np.random.default_rng(int(seed) + 1), env); th = float(env.th); pos = env.pos.copy()
    else: th, pos = rng.uniform(-np.pi, np.pi), np.zeros(2)
    a = th + rng.uniform(-0.3, 0.3); L = pos + D0 * np.array([np.cos(a), np.sin(a)]); lh = th + rng.uniform(-0.3, 0.3)
    ls = 4.0 if stop else (hold if hold is not None else rng.choice(SPEEDS)); nxt = rng.uniform(1.5, 4.0) * (1 if stage > 0.3 else 3)   # early stage: speed changes 3x rarer
    turn_amp = 0.6 * max(0.0, (stage - 0.3) / 0.7)
    v, w, err, close, own, lead, tr = 0.0, 0.0, 0.0, 0, [], [], []; face_cost = front = side = standing = energy = 0.0
    for t in range(steps):
        tt = t * DT
        if stop and tt >= 4.0: ls = 0.0
        elif not stop and hold is None and tt >= nxt: ls = rng.choice(SPEEDS); nxt = tt + rng.uniform(1.5, 4.0) * (1 if stage > 0.3 else 3)
        if t % 25 == 0: lw = rng.uniform(-turn_amp, turn_amp)
        lh += lw * DT; L = L + ls * DT * np.array([np.cos(lh), np.sin(lh)])
        x, dist = senses(pos, th, L, v)
        if cut_speed: x[3] = 0.0
        dr = brain(theta, x) if policy == 'brain' else np.array([const, const])
        if body == 'dot':
            v += (bilin(Tb['speed'], dr[0], dr[1]) - v) * DT / TAU; w += (bilin(Tb['turn'], dr[0], dr[1]) - w) * DT / TAU
            th += w * DT; pos = pos + v * DT * np.array([np.cos(th), np.sin(th)])
        else:
            p0 = env.pos.copy(); leg, bd, info = env.step(ctrl.act(leg, bd, 0.0, (float(dr[0]), float(dr[1])))); d = env.pos - p0
            v = float(d[0] * np.cos(env.th) + d[1] * np.sin(env.th)) / DT; pos, th = env.pos.copy(), float(env.th)
        dist = float(np.hypot(*(L - pos))); err += abs(dist - D0); close += dist < 2.0; own.append(v); lead.append(ls)
        bb = abs(wrap(np.arctan2(L[1] - pos[1], L[0] - pos[0]) - th)); face_cost += FACE * (1 - np.cos(bb)) / 2; energy += abs(v) / 5
        if t >= 150: front += bb < np.deg2rad(30); side += np.deg2rad(60) < bb < np.deg2rad(120); standing += abs(v) < 0.3
        if record: tr.append((pos.copy(), th, L.copy(), ls, v, dr.copy()))
    own, lead = np.array(own), np.array(lead); c = float(np.corrcoef(own, lead)[0, 1]) if own.std() > 1e-6 and lead.std() > 1e-6 else float('nan')
    n2 = max(steps - 150, 1); out = dict(energy=energy / steps, score=-(err + face_cost + ENERGY * energy) / steps - 2.0 * close / steps, err=err / steps, close=close / steps, corr=c, front=front / n2, side=side / n2, standing=standing / n2)
    if record: out.update(trace=tr)
    return out


def test(theta, seeds=range(200_000, 200_100), **kw):
    r = [run(theta, s, **kw) for s in seeds]; f = lambda k: float(np.nanmean([q[k] for q in r]))
    return dict(score=f('score'), err=f('err'), close=f('close'), corr=f('corr'), front=f('front'), side=f('side'), standing=f('standing'), energy=f('energy'), n=len(r))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'table': make_table(); return
    seed, gens, pop, K, CURR = int(E('SEED', '1')), int(E('GENS', '150')), int(E('POP', '64')), int(E('K', '4')), int(E('CURR', '1'))
    name = f'speed_{seed}' + E('TAG', '')
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    rng = np.random.default_rng(seed + 4100); theta = np.concatenate([rng.standard_normal(NI * H) * 0.5, np.zeros(H), rng.standard_normal(2 * H) * 0.5, [0.3, 0.3]]); sigma, lr = 0.1, 0.05
    cfg = dict(energy=ENERGY, face=FACE, seed=seed, gens=gens, pop=pop, K=K, curr=CURR, nparams=NP, d0=D0, speeds=SPEEDS.tolist(), motor=os.path.basename(MOTOR)); print(json.dumps(cfg), flush=True)
    stage_of = lambda g: 1.0 if not CURR else min(1.0, g / (0.6 * gens)); m, v, b1, b2, hist, t0 = np.zeros(NP), np.zeros(NP), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, seeds=range(100_000, 100_030)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  distance error {s['err']:5.2f} m  too close {s['close']:4.0%}  own speed follows leader r={s['corr']:+.2f}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, NP)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([run(th, gseed + j, stage=stage_of(gen))['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta)
    consts = {c: test(theta, policy='const', const=c, seeds=range(200_000, 200_030))['score'] for c in (0.3, 0.4, 0.5, 0.6, 0.7)}; cbest = max(consts, key=consts.get)
    out = dict(changing=test(theta), hold_0=test(theta, hold=0.0), hold_1_5=test(theta, hold=1.5), hold_4=test(theta, hold=4.0), sudden_stop=test(theta, stop=True),
               fixed_pace=test(theta, policy='const', const=cbest), own_speed_sense_cut=test(theta, cut_speed=True),
               legs=test(theta, seeds=range(200_000, 200_030), body='legs'), legs_sudden_stop=test(theta, seeds=range(200_000, 200_030), body='legs', stop=True))
    out['fixed_pace']['drive'] = cbest
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    for k, q in out.items(): print(f"--- {name} {k:20s} distance error {q['err']:5.2f} m  too close {q['close']:4.0%}  own speed follows leader r={q['corr']:+.2f}  leader in front {q['front']:4.0%} beside {q['side']:4.0%}  standing {q['standing']:4.0%}  energy {q['energy']:.2f}", flush=True)


if __name__ == '__main__':
    main()
