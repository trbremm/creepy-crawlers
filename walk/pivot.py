"""Pinned turning practice with a navigation lobe and a motor lobe working together (owner's idea, LOG 2026-12-02).
  SEED=1 python pivot.py
Two parts are trained TOGETHER, on the real legs:
  navigation lobe  a small brain. It sees where the goal direction is (two eyes, 45 degrees left / right, brightness (1 + cos) / 2)
                   and gives two numbers in [-1, 1]: the drive of the left legs and the drive of the right legs.
  motor lobe       the leg rule `legr3` (crawl_reverse.py): each leg follows its own side's drive (1 forward, 0 hold, -1 reverse).
                   It starts from the rule that learned to reverse (runs/rev_legr2_6_1_ft_fr.npz). Its turn command is held at 0:
                   all steering has to come through the two drives.
Practice, as the owner described it:
  pinned   the body centre is pinned in place (it can only turn). A goal direction starts somewhere round the body and keeps
           moving round it (its speed is redrawn every 1.5 s between -1.5 and 1.5 rad/s). Score = - mean |heading error| (rad).
  free     no pin: a target 40 m away at a random bearing. Score = metres gained.
Schedule: the first PINGENS (60%) of the generations use 3 pinned episodes per candidate; after that 1 pinned and 2 free ones.
When both kinds are present their ranks are averaged.
FREEZE=1: the motor lobe is frozen and only the navigation lobe learns (control: does it matter that they learn together?).
Env: SEED, GENS (150), POP (64), FREEZE (0), INIT (the motor rule), PINGENS (0.6), TAG. Outputs runs/pivot_<seed><tag>.npz, results/pivot_<seed><tag>.json.
Tests: pinned tracking error at goal speeds 0, 0.5, 1, 2 rad/s; pinned, time to face a still goal that starts directly behind;
free: turn to face a still far goal behind (time, and how far the body wanders meanwhile); free seeking, 8 bearings;
the drives the lobe gives when the goal is ahead / 90 degrees left / behind; 8 and 12 legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_reverse import LegRev3
from crawl_target import wrap, BEAR
E = os.environ.get
DT, EYES, NB = crawl.DT, np.deg2rad([45.0, -45.0]), 6 * 2 + 6 + 2 * 6 + 2        # navigation lobe: 2 inputs -> 6 tanh -> 2 outputs, 32 numbers


def lobe(tb, bearing):
    x = (1 + np.cos(bearing - EYES)) / 2; h = np.tanh(tb[:12].reshape(6, 2) @ x + tb[12:18]); return np.tanh(tb[18:30].reshape(2, 6) @ h + tb[30:32])


def run(theta, seed, mode='pinned', bearing=None, speed=None, n_legs=6, steps=300, record=False):
    """mode 'pinned': goal direction moving round the body (speed = fixed rad/s, or None = redrawn every 1.5 s).
    mode 'free': target 40 m away at `bearing` (None = random). Returns err (mean |heading error|, rad), gain (m), wander (m of path), face (s until within 20 degrees, or None)."""
    rng = np.random.default_rng(int(seed) + 41); env = crawl.Crawler(n_legs); env.pin = mode == 'pinned'; leg, bd = env.reset(int(seed))
    ctrl = LegRev3(); ctrl.reset(theta[NB:], np.random.default_rng(int(seed) + 1), env); tb = theta[:NB]
    g = rng.uniform(-np.pi, np.pi) if bearing is None else bearing; w = 0.0 if speed is None else speed; T = 40.0 * np.array([np.cos(g), np.sin(g)])
    errs, path, face, tr = [], 0.0, None, []
    for t in range(steps):
        if mode == 'pinned':
            if speed is None and t % 75 == 0: w = rng.uniform(-1.5, 1.5)
            g += w * DT; b = wrap(g - env.th)
        else: d = T - env.pos; b = wrap(np.arctan2(d[1], d[0]) - env.th)
        dr = lobe(tb, b); p0 = env.pos.copy(); leg, bd, info = env.step(ctrl.act(leg, bd, 0.0, (float(dr[0]), float(dr[1])))); path += float(np.hypot(*(env.pos - p0)))
        errs.append(abs(b))
        if face is None and abs(b) < np.deg2rad(20): face = t * DT
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), ctrl.phi.copy(), dr.copy(), g if mode == 'pinned' else None))
    out = dict(err=float(np.mean(errs)), gain=float(40.0 - np.hypot(*(T - env.pos))) if mode == 'free' else 0.0, wander=path, face=face)
    if record: out.update(trace=tr, env=env, target=T)
    return out


def test(theta, L=6, n=10):
    S = range(200_000, 200_000 + n); o = {}; mean = lambda r, k: float(np.mean([q[k] for q in r]))
    for w in (0.0, 0.5, 1.0, 2.0):
        r = [run(theta, s, 'pinned', bearing=None, speed=sg * w, n_legs=L) for s in S for sg in (1, -1)]; o[f'pinned_err_deg_speed_{w}'] = float(np.degrees(mean(r, 'err')))
    r = [run(theta, s, 'pinned', bearing=sg * np.pi * 0.999, speed=0.0, n_legs=L) for s in S for sg in (1, -1)]
    o['pinned_behind'] = dict(faced=float(np.mean([q['face'] is not None for q in r])), seconds=float(np.mean([q['face'] for q in r if q['face'] is not None] or [np.nan])))
    r = [run(theta, s, 'free', bearing=sg * np.pi * 0.999, n_legs=L) for s in S for sg in (1, -1)]
    o['free_behind'] = dict(faced=float(np.mean([q['face'] is not None for q in r])), seconds=float(np.mean([q['face'] for q in r if q['face'] is not None] or [np.nan])), gain=mean(r, 'gain'), path=mean(r, 'wander'))
    r = [run(theta, s * 10 + j, 'free', bearing=np.deg2rad(b), n_legs=L) for j, b in enumerate(BEAR) for s in S]; o['free_seek_gain'] = mean(r, 'gain')
    o['drives_goal_ahead_left90_behind'] = [lobe(theta[:NB], b).round(2).tolist() for b in (0.0, np.pi / 2, np.pi * 0.999)]
    return o


def main():
    seed, gens, pop, freeze, tag = int(E('SEED', '1')), int(E('GENS', '150')), int(E('POP', '64')), int(E('FREEZE', '0')), E('TAG', '')
    init, pg, sigma, lr = E('INIT', 'runs/rev_legr2_6_1_ft_fr.npz'), float(E('PINGENS', '0.6')), 0.1, 0.05
    rng = np.random.default_rng(seed + 2100); motor = np.load(f'{HERE}/{init}', allow_pickle=True)['theta']
    theta = np.concatenate([rng.standard_normal(12) * 0.5, np.zeros(6), rng.standard_normal(12) * 0.5, np.zeros(2), motor]); n = len(theta)
    name = f"pivot_{seed}{'_frozen' if freeze else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(seed=seed, gens=gens, pop=pop, freeze=freeze, init=init, pingens=pg, nparams=n, lobe=NB, motor=len(motor), selfcol=crawl.SELFCOL); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time(); rank = lambda F: np.argsort(np.argsort(F)) / (pop - 1) - 0.5
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, 6, n=2); hist.append(dict(gen=gen, pinned_err=s['pinned_err_deg_speed_1.0'], seek=s['free_seek_gain']))
            print(f"gen {gen:4d}  pinned: heading error {s['pinned_err_deg_speed_1.0']:5.1f} deg at 1 rad/s  free seeking {s['free_seek_gain']:6.2f} m  drives ahead/left/behind {s['drives_goal_ahead_left90_behind']}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n))
        if freeze: eps[:, NB:] = 0
        cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10; early = gen < pg * gens
        Fp = np.array([np.mean([-run(th, gseed + j, 'pinned')['err'] for j in range(3 if early else 1)]) for th in cand]); rk = rank(Fp)
        if not early: rk = (rk + rank(np.array([np.mean([run(th, gseed + 5 + j, 'free')['gain'] for j in range(2)]) for th in cand]))) / 2
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, nb=NB)
    out = dict(legs_6=test(theta, 6), legs_8=test(theta, 8, n=5), legs_12=test(theta, 12, n=5), motor_change=float(np.abs(theta[NB:] - motor).mean()))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = out['legs_6']; print(f"--- {name}: pinned heading error {t['pinned_err_deg_speed_0.0']:.0f} / {t['pinned_err_deg_speed_0.5']:.0f} / {t['pinned_err_deg_speed_1.0']:.0f} / {t['pinned_err_deg_speed_2.0']:.0f} deg at goal speeds 0 / 0.5 / 1 / 2 rad/s; "
                             f"pinned, goal behind: faced in {t['pinned_behind']['seconds']:.1f} s ({t['pinned_behind']['faced']:.0%}); free, goal behind: faced in {t['free_behind']['seconds']:.1f} s ({t['free_behind']['faced']:.0%}), gain {t['free_behind']['gain']:.1f} m; "
                             f"free seeking {t['free_seek_gain']:.1f} m (8 legs {out['legs_8']['free_seek_gain']:.1f}, 12 legs {out['legs_12']['free_seek_gain']:.1f}); drives ahead/left/behind {t['drives_goal_ahead_left90_behind']}; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
