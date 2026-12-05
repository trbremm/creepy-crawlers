"""Body first, then aiming (owner 2026-12-04 21:59 "Yes" to the bugs' recipe: teach the legs what the drives mean, then a separate small
brain to use them). Muscle pairs, segments do not see the target (EYE=1).
  SKILL=body  a fresh shared segment cell gets a 2-number command through the nerve: curl (every joint after the first bends
              curl * CURLMAX * 8 / n) and lean (the first joint bends lean * LEANMAX); new command every 2 s, uniform in [-1, 1]^2, both
              ways, from straight to fully curled. Score = - mean |joint angle - commanded angle| (all ticks) - 0.01 mean activation^2.
  SKILL=aim   a tiny separate brain (5 in: target from the base x, z / L, tip minus target x, z / L, bias; 8 tanh; 2 out = the command)
              drives the frozen body cell (BODY=runs/tbody_body_<seed>.npz) to the reach targets of tentskill (moving every 2 s).
              Score as tentskill reach.
Test (reach): tip distance at the end of each 2 s, split by how far the target is from the base (near / far half, split at the
median over all test targets), for this and for the single cells of tentskill.
Revised 22:25 from the owner's laptop notes (a small run: the body learned shapes, but the same command landed the tip 27-29 cm apart
depending on the previous shape, so every aimer failed): the body score counts only the last 1 s of each command (the held shape,
whatever it came from); the body test adds the pass bar "same command from 3 different earlier shapes: tip spread < 10 cm" next to
"mean joint error < 0.15 rad"; the aimer also sees its last command (7 inputs); and aiming trains and tests on targets sampled by
radius (0.3-1.55 m) and angle (+-1.4 rad from straight down, kept 0.15 m below the ceiling), since tentskill's sampler gives almost
only far targets. The radial test reports bins at 0.4 / 0.8 / 1.2 / 1.45 m."""
import os, sys, json, time
for _k, _v in dict(MUSC='1', EYE='1', H='12', HUB='0').items(): os.environ.setdefault(_k, _v)
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
import tentskill as ts
E = os.environ.get
L, DTT, SECS = tt.LENGTH, ts.DTT, 3 * ts.TPER
CURLMAX, LEANMAX = float(E('CURLMAX', '0.4')), float(E('LEANMAX', '0.5'))   # 2026-12-05 rerun: 1.2, 1.2 (covers targets down to 0.4 m; checked on the shapes first)
AI, AH, AO = 7, 8, 2
RBINS = tuple(float(x) for x in E('RBINS', '0.4,0.8,1.2,1.45').split(','))   # 2026-12-05: 0.35,0.45,0.8,1.2,1.45,1.55 (practised 0.55-1.3)
AN = AI * AH + AH + AH * AO + AO


def radial_target(rng, n):
    for _ in range(100):
        r = rng.uniform(ts.RMIN, ts.RMAX); a = rng.uniform(-1.4, 1.4); p = np.array([r * np.sin(a), tt.BASEZ - r * np.cos(a)])
        if p[1] < tt.BASEZ - 0.15: return p
    return np.array([0.0, tt.BASEZ - 1.0])


def commanded(c, n):
    q = np.full(n, c[0] * CURLMAX * 8 / n); q[0] = c[1] * LEANMAX; return q


class BodyCtl:
    """the body cell; the nerve carries the command (curl, lean, 0, 0, 0)"""
    def __init__(self, theta, n): self.c = ts.CellCtl(theta, n); self.cmd = np.zeros(2)
    def __call__(self, W, own, nerve, loc, P, t): return self.c(W, own, np.array([self.cmd[0], self.cmd[1], 0.0, 0.0, 0.0]), np.zeros_like(loc), P, t)


def aim_act(a, x):
    W1 = a[:AI * AH].reshape(AH, AI); b1 = a[AI * AH:AI * AH + AH]; j = AI * AH + AH; W2 = a[j:j + AH * AO].reshape(AO, AH); b2 = a[j + AH * AO:]
    return np.tanh(W2 @ np.tanh(W1 @ x + b1) + b2)


class AimCtl:
    def __init__(self, aim, body, n): self.a = aim; self.b = BodyCtl(body, n)
    def __call__(self, W, own, nerve, loc, P, t):
        self.b.cmd = aim_act(self.a, np.concatenate([nerve[:4], self.b.cmd, [1.0]])); return self.b(W, own, nerve, loc, P, t)


def body_episode(theta, seed, n=8, record=False):
    rng = np.random.default_rng(int(seed) + 77); W = ts.World('reach', seed, n); T = W.T; nt = int(SECS / DTT); per = int(ts.TPER / DTT)
    ctl = BodyCtl(theta, n); err = np.zeros(nt); e2 = 0.0; cmds = rng.uniform(-1, 1, (3, 2)); tr = []
    for t in range(nt):
        ctl.cmd = cmds[min(2, t // per)]; own, nerve, loc, P = W.senses(W.target(t), 0.0); u, s = ctl(W, own, nerve, loc, P, t)
        T.step(u, s, ts.TICK); err[t] = np.abs(T.d.qpos[:n] - commanded(ctl.cmd, n)).mean(); e2 += np.mean(u ** 2)
        if record: tr.append((T.points().copy(), ctl.cmd.copy()))
    held = np.concatenate([err[i * per + per // 2:(i + 1) * per] for i in range(3)])   # the last 1 s of each command
    out = dict(score=float(-held.mean() - 0.01 * e2 / nt), err=err, held=held)
    if record: out['trace'] = tr
    return out


def body_spread(theta, n=8, ncmd=20, seed=600_000):
    """the same command after 3 different earlier commands (and start poses): spread of the held tip (mean max pairwise distance, m)"""
    rng = np.random.default_rng(seed); per = int(ts.TPER / DTT); sp = []   # a command lasts TPER s, as a reach target
    for i in range(ncmd):
        c = rng.uniform(-1, 1, 2); tips = []
        for h in range(3):
            W = ts.World('reach', seed + 10 * i + h, n); T = W.T; ctl = BodyCtl(theta, n); prev = rng.uniform(-1, 1, 2)
            for t in range(2 * per):
                ctl.cmd = prev if t < per else c; own, nerve, loc, P = W.senses(W.target(0), 0.0); u, s = ctl(W, own, nerve, loc, P, t); T.step(u, s, ts.TICK)
            tips.append(T.points()[-1])
        tips = np.array(tips); sp.append(max(np.hypot(*(tips[a] - tips[b])) for a in range(3) for b in range(a + 1, 3)))
    return float(np.mean(sp))


def radial_test(mk, n=8, per_bin=30):
    """tip distance at the end of 2 s for targets at fixed radii (random angle), from the tentskill reach start states"""
    out = {}; rng = np.random.default_rng(700_000); per = int(ts.TPER / DTT)
    for r in RBINS:
        D = []
        for j in range(per_bin):
            for _ in range(100):
                a = rng.uniform(-1.4, 1.4); p = np.array([r * np.sin(a), tt.BASEZ - r * np.cos(a)])
                if p[1] < tt.BASEZ - 0.15: break
            W = ts.World('reach', 700_000 + j, n); W.targets = [p, p, p]; T = W.T; c = mk(n); d = []
            for t in range(per):
                own, nerve, loc, P = W.senses(p, 0.0); u, s = c(W, own, nerve, loc, P, t); T.step(u, s, ts.TICK); d.append(np.hypot(*(T.points()[-1] - p)))
            D.append(np.mean(d[-per // 4:]))
        out[f'{r}m'] = dict(end_cm=float(100 * np.mean(D)), within_10cm=float((np.array(D) < 0.1).mean()))
    return out


def reach_test(mk, n=8, nep=40):
    """end distance per target, with the target's distance from the base, over the tentskill reach test worlds"""
    per = int(ts.TPER / DTT); D, R = [], []
    for s in range(nep):
        r = ts.episode('reach', mk(n), 400_000 + s, n); W = ts.World('reach', 400_000 + s, n)
        for i in range(3): D.append(r['dist'][i * per:(i + 1) * per][-per // 4:].mean()); R.append(np.hypot(*(W.targets[i] - np.array([0.0, tt.BASEZ]))))
    return np.array(D), np.array(R)


def summary(D, R, med):
    near, far = R < med, R >= med
    return dict(end_cm=float(100 * D.mean()), within_10cm=float((D < 0.1).mean()), near_end_cm=float(100 * D[near].mean()), far_end_cm=float(100 * D[far].mean()),
                near_within_10cm=float((D[near] < 0.1).mean()), far_within_10cm=float((D[far] < 0.1).mean()))


def es(f, theta, name, seed, gens, pop=64, K=3, sigma=0.1, lr=0.03):
    rng = np.random.default_rng(seed + 9300); nn = len(theta); mom, v, b1, b2, hist, t0 = np.zeros(nn), np.zeros(nn), 0.9, 0.999, [], time.time()
    ck = f'{HERE}/runs/{name}_last.npz'; g0 = 0
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); theta, mom, v, g0, hist = z['theta'], z['mom'], z['v'], int(z['gen']), list(z['hist']); rng.bit_generator.state = z['rng'].item(); print('resumed at', g0, flush=True)
    for gen in range(g0, gens + 1):
        if gen % 10 != 0: np.savez(ck[:-4] + '_tmp.npz', theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object)); os.replace(ck[:-4] + '_tmp.npz', ck)   # every generation, written atomically: runs survive being stopped (2026-12-05)
        if gen % 10 == 0:
            np.savez(ck[:-4] + '_tmp.npz', theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object)); os.replace(ck[:-4] + '_tmp.npz', ck)
            s = float(np.mean([f(theta, 100_000 + j) for j in range(16)]))
            if not hist or hist[-1]['gen'] != gen: hist.append(dict(gen=gen, score=s))
            print(f'gen {gen:4d}  score {s:7.3f}  {time.time() - t0:5.0f}s', flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, nn)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([f(th, gseed + j) for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); mom = b1 * mom + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (mom / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    return theta, hist, time.time() - t0


def main():
    skill, seed, gens = E('SKILL', 'body'), int(E('SEED', '1')), int(E('GENS', '150'))
    hs = (f'_h{ts.H}' if ts.H != 12 else '') + E('TAGB', ''); name = f'tbody_{skill}_{seed}{hs}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    if skill == 'body':
        theta0 = ts.brain_init(np.random.default_rng(seed + 9200)); print(json.dumps(dict(skill=skill, seed=seed, gens=gens, nparams=len(theta0))), flush=True)
        theta, hist, sec = es(lambda th, sd: body_episode(th, sd)['score'], theta0, name, seed, gens)
        np.savez(f'{HERE}/runs/{name}.npz', theta=theta)
        err = {nn: float(np.mean([body_episode(theta, 400_000 + s, nn)['held'].mean() for s in range(40)])) for nn in (8, 16)}
        spread = body_spread(theta)
        out = dict(held_joint_error_rad_n8=err[8], held_joint_error_rad_n16=err[16], tip_spread_same_command_cm=100 * spread,
                   pass_bar=bool(err[8] < 0.15 and spread < 0.10))
    else:
        body = np.load(f'{HERE}/{E("BODY", f"runs/tbody_body_{seed}{hs}.npz")}')['theta']
        a0 = np.random.default_rng(seed + 9250).standard_normal(AN) * 0.3; print(json.dumps(dict(skill=skill, seed=seed, gens=gens, nparams=AN)), flush=True)
        ts.sample_target = radial_target   # aiming trains on targets spread by radius
        theta, hist, sec = es(lambda a, sd: ts.episode('reach', AimCtl(a, body, 8), sd, 8)['score'], a0, name, seed, gens)
        np.savez(f'{HERE}/runs/{name}.npz', theta=theta)
        out = dict(radial_n8=radial_test(lambda n: AimCtl(theta, body, n)), radial_n16=radial_test(lambda n: AimCtl(theta, body, n), n=16))
    json.dump(dict(skill=skill, seed=seed, gens=gens, history=hist, test=out, seconds=round(sec)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + json.dumps(out), flush=True)


def single_cells():
    """near / far test of the earlier single cells (run with the matching env: EYE=0 H=12 for _musc, EYE=1 H=19 for _musc_h19_eye)"""
    out = {}
    for f in sys.argv[2:]:
        th = np.load(f'{HERE}/{f}')['theta']; D, R = reach_test(lambda n: ts.CellCtl(th, n)); med = float(np.median(R)); out[f] = dict(median_target_distance=med, n8=summary(D, R, med), radial_n8=radial_test(lambda n: ts.CellCtl(th, n)))
        print(f, json.dumps(out[f]), flush=True)
    return out


def anim(seed, path, n=8, wseed=400_003):
    """the body cell following commands (left) and the aimed body reaching (right)"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    body = np.load(f'{HERE}/runs/tbody_body_{seed}.npz')['theta']; aim = np.load(f'{HERE}/runs/tbody_aim_{seed}.npz')['theta']
    rb = body_episode(body, wseed, n, record=True); ra = ts.episode('reach', AimCtl(aim, body, n), wseed, n, record=True)
    fig, axs = plt.subplots(1, 2, figsize=(5.6, 3.4)); nt = len(rb['trace'])
    def arm(ax, P, col):
        for j in range(n): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=col, lw=1.5 + 8 * tt.radii(n)[j] / tt.R0, solid_capstyle='round')
    def draw(i):
        for ax in axs: ax.clear(); ax.fill_between([-1.8, 1.8], tt.BASEZ + 0.06, tt.BASEZ + 0.2, color='0.3'); ax.set_xlim(-1.8, 1.8); ax.set_ylim(0, tt.BASEZ + 0.2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
        P, c = rb['trace'][i]; q = commanded(c, n); a = np.cumsum(q); sl = L / n
        G = np.vstack([[0, tt.BASEZ], np.array([0, tt.BASEZ]) + np.cumsum(sl * np.stack([-np.sin(a), -np.cos(a)], 1), 0)])
        axs[0].plot(G[:, 0], G[:, 1], '--', color='0.6', lw=1); arm(axs[0], P, (0.75, 0.35, 0.55))
        axs[0].set_title(f'body school: command curl {c[0]:+.2f}, lean {c[1]:+.2f}\n(dashed = commanded shape)  t {i * DTT:.1f} s', fontsize=7)
        P, tgt, s = ra['trace'][i]; arm(axs[1], P, (0.75, 0.35, 0.55)); axs[1].plot(*tgt, 'x', color='g', ms=9, mew=2)
        axs[1].set_title(f'aiming brain + frozen body\ntip {100 * ra["dist"][i]:.0f} cm  t {i * DTT:.1f} s', fontsize=7)
    a = FuncAnimation(fig, draw, frames=range(0, nt, 2)); a.save(path, writer=PillowWriter(fps=25)); return path


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'single': json.dump(single_cells(), open(f'{HERE}/results/{os.environ.get("OUT", "tbody_single")}.json', 'w'), indent=1)
    else: main()
