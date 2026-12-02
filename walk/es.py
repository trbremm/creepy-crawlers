"""Evolution strategies (OpenAI-ES: antithetic Gaussian perturbations, centred-rank fitness shaping, Adam) for Walker2d-v5.
Run from this folder:  KIND=cpg SEED=0 python es.py
Env: KIND (cpg | cpgfix | mlp | sine), SEED (0), BUDGET (environment steps for the search, default 10e6), POP (64, even),
     SIGMA (0.05), LR (0.03), WORKERS (4), K (2 oscillator scales), CMD (0; 1 = a target-speed command, see rollout), TAG,
     FIT (fwd | std): the fitness the search maximises. std = the standard Walker2d-v5 return, which pays 1 per step for
       staying upright, so standing still scores about 1,000 (the pilot's cpg and mlp both learned to stand).
       fwd (default) = the same return without that upright bonus: forward progress minus the control cost.
       Reported for every evaluation regardless of FIT: standard return, episode length and distance travelled.
Every perturbation gets one rollout; all members of a generation share the same environment seed (common random numbers).
Every EVAL_EVERY (10) generations the current mean parameters are scored on 5 fixed evaluation seeds; that curve, against
environment steps used by the search, is what controllers are compared on. Evaluation steps are not counted in the budget.
Outputs: runs/<name>.npz (best-by-evaluation and final parameters), results/<name>.json (config + history). Never overwrites."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import controllers as C
E = os.environ.get
FIT = E('FIT', 'fwd')
_env = None


def get_env():
    global _env
    if _env is None:
        import gymnasium as gym
        _env = gym.make('Walker2d-v5')
        u = _env.unwrapped; import mujoco
        _env._feet = [mujoco.mj_name2id(u.model, mujoco.mjtObj.mjOBJ_BODY, n) for n in ('foot', 'foot_left')]
    return _env


def contacts(env):
    """Foot-contact flags (right, left): is any contact point attached to a geom of that foot body?"""
    u = env.unwrapped; d, m = u.data, u.model; out = np.zeros(2)
    for k in range(d.ncon):
        c = d.contact[k]
        for b in (m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]):
            if b == env._feet[0]: out[0] = 1
            elif b == env._feet[1]: out[1] = 1
    return out


def rollout(ctrl, theta, seed, cmd=None, push=None, steps=1000, record=False):
    """One episode. cmd: target forward speed (m/s) or None. With a command, the reward replaces the forward-speed term by
    -|speed - cmd| + 1 (so standing still is not optimal unless cmd = 0); otherwise the standard Walker2d-v5 reward.
    push: (step, force in N along x, duration in steps) applied to the torso. Returns dict(ret, steps, dist, speed[, trace])."""
    env = get_env(); u = env.unwrapped; obs, _ = env.reset(seed=int(seed)); rng = np.random.default_rng(int(seed))
    ctrl.reset(theta, rng); ret, alive, x0, t = 0.0, 0.0, float(u.data.qpos[0]), 0; tr = []
    for t in range(1, steps + 1):
        con = contacts(env); a = ctrl.act(C.sense(obs, con), 0.0 if cmd is None else cmd / 3)
        if push is not None: u.data.xfrc_applied[1, 0] = push[1] if push[0] <= t < push[0] + push[2] else 0.0
        obs, r, term, trunc, info = env.step(a)
        if cmd is not None: r = r - info['reward_forward'] + 1.0 - abs(info['x_velocity'] - cmd)
        ret += r; alive += info['reward_survive']
        if record: tr.append((info['x_position'], info['x_velocity'], con[0], con[1], *u.data.qpos[3:9]))
        if term or trunc: break
    if push is not None: u.data.xfrc_applied[1, 0] = 0.0
    dist = float(u.data.qpos[0]) - x0
    out = dict(ret=float(ret), steps=t, dist=dist, speed=dist / (t * C.DT), fit=float(ret - alive) if FIT == 'fwd' else float(ret))
    if record: out['trace'] = np.array(tr)
    return out


_ctrl = None


def _work(args):
    global _ctrl
    spec, thetas, seed, cmds = args
    if _ctrl is None or _ctrl[0] != spec: _ctrl = (spec, C.make(*spec))
    return [(r['fit'], r['steps'], r['ret'], r['dist']) for r in (rollout(_ctrl[1], th, seed, c) for th, c in zip(thetas, cmds))]


def evaluate(pool, spec, theta, seeds, cmd_fn=None, workers=4):
    cmds = [None if cmd_fn is None else cmd_fn(s) for s in seeds]
    jobs = [(spec, [theta], s, [c]) for s, c in zip(seeds, cmds)]
    return [r[0] for r in pool.map(_work, jobs)]


def cmd_for(seed):       # training/evaluation target speeds: uniform in [0.5, 3] m/s, fixed by the seed
    return float(np.random.default_rng(int(seed) + 777).uniform(0.5, 3.0))


def main():
    import multiprocessing as mp
    kind, seed = E('KIND', 'cpg'), int(E('SEED', '0')); budget = float(E('BUDGET', '10e6')); pop = int(E('POP', '64'))
    sigma, lr, workers, K, cmd = float(E('SIGMA', '0.05')), float(E('LR', '0.03')), int(E('WORKERS', '4')), int(E('K', '2')), int(E('CMD', '0'))
    every = int(E('EVAL_EVERY', '10')); tag = E('TAG', '')
    spec = (kind, bool(cmd), K, seed); ctrl = C.make(*spec); rng = np.random.default_rng(seed); theta = ctrl.init(rng); n = ctrl.n
    name = f"es_{kind}{'_cmd' if cmd else ''}_K{K}_{seed}{tag}"; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)
    cfg = dict(fit=FIT, kind=kind, seed=seed, budget=budget, pop=pop, sigma=sigma, lr=lr, workers=workers, K=K, cmd=cmd, nparams=n, eval_every=every)
    print(json.dumps(cfg), flush=True)
    m, v, b1, b2 = np.zeros(n), np.zeros(n), 0.9, 0.999; used, gen, hist, best = 0, 0, [], (-np.inf, theta.copy()); t0 = time.time()
    eval_seeds = [100_000 + i for i in range(5)]; cf = cmd_for if cmd else None
    with mp.Pool(workers) as pool:
        while used < budget:
            if gen % every == 0:
                ev = np.array(evaluate(pool, spec, theta, eval_seeds, cf)).mean(0); R, L = float(ev[0]), float(ev[1])
                hist.append(dict(gen=gen, steps=used, eval_fit=R, eval_len=L, eval_ret=float(ev[2]), eval_dist=float(ev[3]), sec=round(time.time() - t0)))
                if R > best[0]: best = (R, theta.copy())
                print(f'gen {gen:5d}  steps {used / 1e6:6.2f}M  eval fitness {R:8.1f}  distance {ev[3]:6.2f} m  length {L:6.1f}  std return {ev[2]:7.1f}  best fitness {best[0]:8.1f}  {time.time() - t0:5.0f}s', flush=True)
            eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps])
            gseed = seed * 1_000_000 + gen; c = None if cf is None else cf(gseed)
            chunks = np.array_split(np.arange(pop), workers)
            res = pool.map(_work, [(spec, cand[ix], gseed, [c] * len(ix)) for ix in chunks])
            F = np.array([r[0] for ch in res for r in ch]); used += sum(r[1] for ch in res for r in ch)
            rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma)
            gen += 1; m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
            theta = theta + lr * (m / (1 - b1 ** gen)) / (np.sqrt(v / (1 - b2 ** gen)) + 1e-8)
        ev = np.array(evaluate(pool, spec, theta, eval_seeds, cf)).mean(0); R, L = float(ev[0]), float(ev[1])
        hist.append(dict(gen=gen, steps=used, eval_fit=R, eval_len=L, eval_ret=float(ev[2]), eval_dist=float(ev[3]), sec=round(time.time() - t0)))
        if R > best[0]: best = (R, theta.copy())
        # final score of the best parameters on 20 fresh seeds (not used for selection)
        fin = evaluate(pool, spec, best[1], [200_000 + i for i in range(20)], cf)
    fin = np.array(fin)
    final = dict(fit_mean=float(fin[:, 0].mean()), ret_mean=float(fin[:, 2].mean()), dist_mean=float(fin[:, 3].mean()), dist_min=float(fin[:, 3].min()),
                 len_mean=float(fin[:, 1].mean()), full_episodes=int((fin[:, 1] == 1000).sum()), n=20)
    np.savez(f'{HERE}/runs/{name}.npz', best=best[1], final=theta, spec=np.array(spec, dtype=object))
    json.dump(dict(config=cfg, history=hist, best_eval=best[0], final_test=final, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: best eval fitness {best[0]:.1f}; best parameters on 20 fresh seeds: {json.dumps(final)}; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
