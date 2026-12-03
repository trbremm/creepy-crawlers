"""Learning to reverse (owner's request, LOG 2026-12-02): a second command for the legs, "drive".
  SEED=1 INIT=runs/target_legg_6_1.npz python crawl_reverse.py
drive = 1 walk forward (and steer with the turn command, as before), 0 stand still, -1 walk backward.
Rule `legr` (33 parameters) = legg (28) + 5. With e = (drive - 1) / 2 (0 when driving forward, -1/2 at stop, -1 in reverse):
  the phase rate gets + Fd * e (1), the swing and lift oscillation are scaled by (1 + ... + Gd * e) (2), the joint outputs get + Wd * e (2).
The 5 start at zero, so with drive = 1 an INIT legg rule behaves exactly as trained. (A swing gain Gd = 2 would flip the swing
at drive = -1 and give no swing at drive = 0; whether training finds that or something else is the question.)
Training: every candidate does 4 episodes per generation: 2 forward with a target at a random bearing (score = metres gained),
1 reverse with the turn command 0 (score = metres moved backward along its own body axis - metres of sideways drift),
1 stop (score = - metres of path walked). The three tasks' ranks are averaged, so no task dominates by its units.
TASKS (default 'frs') picks which of forward / reverse / stop are trained: 'fr' = no stop task (follow-up, LOG 2026-12-02 13:10:
with all three, 3 of 3 runs learned to stand still for reverse as well).
KIND=legr2 (56 parameters; LOG 2026-12-02 14:20): the drive shifts EVERY number of the rule, including the phase lags between
neighbouring legs: rule(drive) = legg + (1 - drive) / 2 * delta, delta = 28 numbers starting at zero. (Hand checks showed that no
simple sign flip of swing, phase direction or coupling lags makes a trained rule walk backward.)
KIND=legr3 (owner: "teach them to steer by reversing one side", LOG 2026-12-02): the same 56 numbers as legr2, but the drive is
per SIDE: drive = (left, right). Each leg uses the rule for its own side's drive, so (-1, 1) = left legs reverse, right legs walk:
a turn on the spot, like a tank. Task 't' trains it: one episode with (-1, 1) and one with (1, -1), turn command 0;
score = radians turned in the right direction (left side reversed = turn left) - metres the body centre wandered.
INIT may be a trained legr2 rule (all 56 numbers are taken).
Env: KIND (legr), SEED, INIT, TASKS, GENS (150), POP (64), LEGS (6), STEPS (300), TAG. Outputs runs/rev_legr_<legs>_<seed><tag>.npz, results/rev_....json.
Tests: forward steering (8 bearings), reverse, stop, half drive (0.5 and -0.5, never trained), steering while reversing
(turn command +-0.5, never trained), and 8 and 12 legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_target import LegGain, wrap, BEAR
E = os.environ.get
TASKS = E('TASKS', 'frs')


class LegRev(LegGain):
    def __init__(self, n_legs=None): super().__init__(); self.n = 33

    def init(self, rng): return np.concatenate([super().init(rng), np.zeros(5)])

    def reset(self, theta, rng, env): super().reset(theta, rng, env); self.Fd, self.Gd, self.Wd = theta[28], theta[29:31], theta[31:33]

    def act(self, leg, body, cmd=0.0, drive=1.0):
        n = len(leg); c = cmd * self.side; e = (drive - 1) / 2; f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp + self.Fd * e)) + 2 * np.pi * coup) * crawl.DT
        osc = np.stack([np.cos(self.phi), np.sin(self.phi)], 1) @ self.W[:, :2].T * (1 + c[:, None] * self.G + e * self.Gd)
        rest = np.concatenate([leg, c[:, None], np.ones((n, 1))], 1) @ self.W[:, 2:].T
        return np.tanh(osc + rest + e * self.Wd)


class LegRev2(LegGain):
    def __init__(self, n_legs=None): super().__init__(); self.n = 56

    def init(self, rng): return np.concatenate([super().init(rng), np.zeros(28)])

    def reset(self, theta, rng, env): super().reset(theta[:28], rng, env); self.th = theta; self.cw0 = None

    def act(self, leg, body, cmd=0.0, drive=1.0):
        t = self.th[:28] + (1 - drive) / 2 * self.th[28:]
        self.w0 = 2 * np.pi * 1.5 * np.exp(t[0]); self.Fp = t[1:6]; self.cw = t[6:9]; self.cpsi = t[9:12]; self.W = t[12:26].reshape(2, 7); self.G = t[26:28]
        return super().act(leg, body, cmd)


class LegRev3(LegRev2):
    def act(self, leg, body, cmd=0.0, drive=1.0):
        n = len(leg); d = np.where(self.side > 0, *drive) if np.ndim(drive) else np.full(n, float(drive))      # side > 0 = left legs
        t = self.th[None, :28] + ((1 - d) / 2)[:, None] * self.th[None, 28:]; c = cmd * self.side              # one rule per leg, (n, 28)
        w0 = 2 * np.pi * 1.5 * np.exp(t[:, 0]); Fp, cw, cpsi, W, G = t[:, 1:6], t[:, 6:9], t[:, 9:12], t[:, 12:26].reshape(n, 2, 7), t[:, 26:28]
        f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        coup = (self.ok * cw * np.sin(self.phi[self.nb] - self.phi[:, None] - cpsi)).sum(1)
        self.phi = self.phi + (w0 * (1 + np.tanh((f * Fp).sum(1))) + 2 * np.pi * coup) * crawl.DT
        osc = np.einsum('nk,njk->nj', np.stack([np.cos(self.phi), np.sin(self.phi)], 1), W[:, :, :2]) * (1 + c[:, None] * G)
        rest = np.einsum('nk,njk->nj', np.concatenate([leg, c[:, None], np.ones((n, 1))], 1), W[:, :, 2:])
        return np.tanh(osc + rest)


KIND = E('KIND', 'legr'); Rule = {'legr': LegRev, 'legr2': LegRev2, 'legr3': LegRev3}[KIND]


def rollout(ctrl, theta, seed, drive=1.0, bearing=None, cmd=0.0, n_legs=6, steps=300, D=40.0, record=False):
    """bearing given -> steer to a target at that bearing (turn command = its bearing / 90 degrees); otherwise a fixed turn command.
    Returns gain (m towards the target), fwd (m moved along the body's own axis, negative = backward), side (m of sideways motion,
    absolute, summed), path (m walked), turn (rad turned)."""
    env = crawl.Crawler(n_legs); leg, body = env.reset(int(seed)); ctrl.reset(theta, np.random.default_rng(int(seed) + 1), env)
    T = D * np.array([np.cos(bearing), np.sin(bearing)]) if bearing is not None else None; fwd = side = path = 0.0; tr = []
    for t in range(steps):
        if T is not None: d = T - env.pos; cmd = float(np.clip(wrap(np.arctan2(d[1], d[0]) - env.th) / (np.pi / 2), -1, 1))
        leg, body, info = env.step(ctrl.act(leg, body, cmd, drive)); fwd += body[0] * crawl.DT; side += abs(body[1]) * crawl.DT; path += float(np.hypot(body[0], body[1])) * crawl.DT
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), ctrl.phi.copy(), cmd, drive))
    out = dict(gain=float(D - np.hypot(*(T - env.pos))) if T is not None else 0.0, fwd=float(fwd), side=float(side), path=float(path), turn=float(env.th))
    if record: out.update(trace=tr, env=env, target=T)
    return out


def test(theta, L=6, steps=300, n=10):
    c = Rule(); S = range(200_000, 200_000 + n); mean = lambda r, k: float(np.mean([q[k] for q in r])); o = {}
    o['forward_steer_gain'] = mean([rollout(c, theta, s * 10 + j, 1.0, np.deg2rad(b), n_legs=L, steps=steps) for j, b in enumerate(BEAR) for s in S], 'gain')
    for name, d in (('forward', 1.0), ('half_forward', 0.5), ('stop', 0.0), ('half_reverse', -0.5), ('reverse', -1.0)):
        r = [rollout(c, theta, s, d, n_legs=L, steps=steps) for s in S]; o[name] = dict(fwd=mean(r, 'fwd'), side=mean(r, 'side'), path=mean(r, 'path'), turn=mean(r, 'turn'))
    if KIND == 'legr3':
        for name, d in (('spin_left_side_reversed', (-1.0, 1.0)), ('spin_right_side_reversed', (1.0, -1.0)), ('left_side_stopped', (0.0, 1.0)), ('right_side_stopped', (1.0, 0.0))):
            r = [rollout(c, theta, s, d, n_legs=L, steps=steps) for s in S]; o[name] = dict(turn=mean(r, 'turn'), path=mean(r, 'path'), fwd=mean(r, 'fwd'))
    for name, cm in (('reverse_turn_cmd_plus', 0.5), ('reverse_turn_cmd_minus', -0.5)):
        r = [rollout(c, theta, s, -1.0, cmd=cm, n_legs=L, steps=steps) for s in S]; o[name] = dict(fwd=mean(r, 'fwd'), turn=mean(r, 'turn'))
    return o


def main():
    seed, init, gens, pop = int(E('SEED', '1')), E('INIT', ''), int(E('GENS', '150')), int(E('POP', '64'))
    L, steps, tag, sigma, lr = int(E('LEGS', '6')), int(E('STEPS', '300')), E('TAG', ''), 0.1, 0.05
    ctrl = Rule(); rng = np.random.default_rng(seed + 1500); theta = ctrl.init(rng); n = ctrl.n
    if init: t0_ = np.load(f'{HERE}/{init}', allow_pickle=True)['theta']; theta = t0_.copy() if len(t0_) == n else np.concatenate([t0_[:28], np.zeros(n - 28)])
    name = f"rev_{KIND}_{L}_{seed}{'_ft' if init else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(kind=KIND, tasks=TASKS, selfcol=crawl.SELFCOL, seed=seed, init=init, gens=gens, pop=pop, legs=L, steps=steps, sigma=sigma, lr=lr, nparams=n); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time(); start = test(theta, L, steps, n=3)
    rank = lambda F: (np.argsort(np.argsort(F)) / (pop - 1) - 0.5)
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, L, steps, n=3); hist.append(dict(gen=gen, steer=s['forward_steer_gain'], reverse=s['reverse']['fwd'], stop=s['stop']['path']))
            print(f"gen {gen:4d}  forward steering gain {s['forward_steer_gain']:6.2f} m  reverse {s['reverse']['fwd']:6.2f} m  stop: path {s['stop']['path']:5.2f} m  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        bs = np.random.default_rng(gseed + 5).uniform(-np.pi, np.pi) + np.array([0, np.pi]); Ff, Fr, Fs, Ft = np.zeros(pop), np.zeros(pop), np.zeros(pop), np.zeros(pop)
        for i, th in enumerate(cand):
            Ff[i] = np.mean([rollout(ctrl, th, gseed + j, 1.0, b, n_legs=L, steps=steps)['gain'] for j, b in enumerate(bs)])
            if 'r' in TASKS: r = rollout(ctrl, th, gseed + 2, -1.0, n_legs=L, steps=steps); Fr[i] = -r['fwd'] - r['side']
            if 's' in TASKS: Fs[i] = -rollout(ctrl, th, gseed + 3, 0.0, n_legs=L, steps=steps)['path']
            if 't' in TASKS: a = rollout(ctrl, th, gseed + 4, (-1.0, 1.0), n_legs=L, steps=steps); b = rollout(ctrl, th, gseed + 5, (1.0, -1.0), n_legs=L, steps=steps); Ft[i] = a['turn'] - b['turn'] - a['path'] - b['path']
        rk = sum(rank(F_) for k_, F_ in (('f', Ff), ('r', Fr), ('s', Fs), ('t', Ft)) if k_ in TASKS) / len(TASKS)
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=KIND, legs=L)
    if KIND == 'legr3': print('spin tests (rad turned in 6 s, + = left; m of path): ' + '; '.join(f"{k} {v['turn']:.2f} rad / {v['path']:.1f} m" for k, v in test(theta, L, steps).items() if isinstance(v, dict) and 'turn' in v and 'path' in v and 'side' not in v), flush=True)
    out = dict(start=start, legs_6=test(theta, L, steps), legs_8=test(theta, 8, steps, n=5), legs_12=test(theta, 12, steps, n=5), drive_params=theta[28:].tolist())
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = out['legs_6']; print(f"--- {name}: forward steering {t['forward_steer_gain']:.1f} m (start {start['forward_steer_gain']:.1f}); forward {t['forward']['fwd']:.1f} m, half {t['half_forward']['fwd']:.1f}, stop path {t['stop']['path']:.2f}, "
                             f"half reverse {t['half_reverse']['fwd']:.1f}, reverse {t['reverse']['fwd']:.1f} m (sideways {t['reverse']['side']:.1f}); reverse with turn +0.5 / -0.5: {t['reverse_turn_cmd_plus']['turn']:.2f} / {t['reverse_turn_cmd_minus']['turn']:.2f} rad; "
                             f"8 legs reverse {out['legs_8']['reverse']['fwd']:.1f}, 12 legs {out['legs_12']['reverse']['fwd']:.1f}; drive weights {np.round(theta[28:], 2).tolist()}; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
