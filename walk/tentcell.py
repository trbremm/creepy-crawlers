"""One shared segment cell runs every segment of the hanging tentacle (tentacle.py). First two lessons: hang still, curl on command.
  SEED=1 VAR=msg python tentcell.py        train (evolution, as skills.py), then test -> runs/tcell_<var>_<seed>.npz, results/tcell_<var>_<seed>.json
  python tentcell.py baselines              passive tentacle and a tuned hand PD controller on the same tests -> results/tcell_baselines.json
The cell (the same numbers in every segment, like the leg rule and the worm cell): every 0.02 s each segment's cell sees
  its own senses (5): bend / JMAX, bend speed (tanh(v / 5)), its angle from straight down (sin, cos), touch;
  a message from the segment above and one from the segment below (M = 3 numbers each, from the last tick);
  the command c in [-1, 1] only if VAR=bcast (every cell hears it, like a hormone); with VAR=msg only the top cell gets it, as the
  first number of its "message from above" (the ceiling end), so the command has to travel down the tentacle cell by cell;
and gives: the torque of its own joint (tanh), a message up and a message down (tanh). Bottom cell: message from below = 0.
H = 10 tanh units; (5 + 2M + 1 + 1) * H + H + (1 + 2M) * (H + 1) = 217 numbers, for any number of segments.
Lesson (one school, both lessons): an episode of 6 s starts from a random bent, moving pose; the command changes every 2 s,
drawn as 0 (hang still) with probability 1/3, else uniform in [-1, 1]. The target shape is a uniform curl: every joint at
c * KTOT / n (KTOT = 2.5 rad, about 143 degrees in total, the same shape for any n). Score = - mean over ticks and joints of
|bend - target| (rad) - 0.02 * mean torque^2. Tests (40 episodes each, fixed seeds): hang still from a bent pose (c = 0 throughout);
holding each command c in (-1, -0.5, 0.5, 1) from straight; switching; and the same cell on 12 and 16 segments untrained.
Env: SEED, VAR (msg | bcast), GENS (300), POP (64), K (4), N (8), TAG."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
E = os.environ.get
M, H, NS, KTOT, TICK, SECS = 3, 10, 5, 2.5, 10, 6.0      # TICK = physics steps (2 ms) per control tick
NI, NO = NS + 2 * M + 1 + 1, 1 + 2 * M


class Cell:
    n = NI * H + H + NO * H + NO

    @staticmethod
    def init(rng): return np.concatenate([rng.standard_normal(NI * H) * 0.5, np.zeros(H), rng.standard_normal(NO * H) * 0.3, np.zeros(NO)])

    @staticmethod
    def act(theta, X):
        i = NI * H; W1 = theta[:i].reshape(H, NI); b1 = theta[i:i + H]; j = i + H; W2 = theta[j:j + NO * H].reshape(NO, H); b2 = theta[j + NO * H:]
        return np.tanh(np.tanh(X @ W1.T + b1) @ W2.T + b2)


class Controller:
    """Runs the cell on every segment, keeping the messages between ticks."""
    def __init__(self, theta, n, var):
        self.theta, self.n, self.var = theta, n, var; self.up = np.zeros((n, M)); self.down = np.zeros((n, M))

    def __call__(self, sen, c):
        n = self.n; above = np.zeros((n, M)); below = np.zeros((n, M))
        above[1:] = self.down[:-1]; below[:-1] = self.up[1:]       # what the segment above sent down; what the one below sent up
        if self.var == 'msg': above[0, 0] = c
        X = np.concatenate([sen, above, below, np.full((n, 1), c if self.var == 'bcast' else 0.0), np.ones((n, 1))], 1)
        o = Cell.act(self.theta, X); self.up, self.down = o[:, 1:1 + M], o[:, 1 + M:]; return o[:, 0]


def pd_policy(kp, kd):
    def f(T, c):
        q, v = T.d.qpos[:T.n], T.d.qvel[:T.n]; return np.clip(kp * (c * KTOT / T.n - q) - kd * v, -1, 1)
    return f


def episode(policy, seed, n=8, cmds=None, start='bent', record=False):
    """policy: callable(senses (n, NS), c) -> torques, or a hand policy f(T, c) with attribute hand=True.
    cmds: list of 3 commands (one per 2 s) or None = drawn as in training. Returns the score and the pieces."""
    rng = np.random.default_rng(int(seed)); T = tt.Tentacle(n, floor=False)
    if cmds is None: cmds = [0.0 if rng.random() < 1 / 3 else float(rng.uniform(-1, 1)) for _ in range(3)]
    q0 = rng.normal(0, 0.25, n) * 8 / n if start == 'bent' else np.zeros(n); T.reset(q0)
    if start == 'bent': T.d.qvel[:n] = rng.normal(0, 0.5, n); tt.mujoco.mj_forward(T.m, T.d)
    nt = int(SECS / (TICK * 0.002)); err = np.zeros(nt); tq2 = 0.0; tr = []
    for t in range(nt):
        c = cmds[min(2, int(t * TICK * 0.002 // 2.0))]; q, v = T.d.qpos[:n], T.d.qvel[:n]; a = np.cumsum(q)
        if getattr(policy, 'hand', False): u = policy(T, c)
        else:
            sen = np.stack([q / tt.JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), np.zeros(n) if T.d.ncon == 0 else np.tanh(T.touch() / 5)], 1); u = policy(sen, c)
        T.step(u, np.zeros(n), TICK); err[t] = np.mean(np.abs(T.d.qpos[:n] - c * KTOT / n)) * n / 8   # in "8-segment radians" so n is comparable
        tq2 += np.mean(u ** 2)
        if record: tr.append((T.points().copy(), c))
    out = dict(score=float(-err.mean() - 0.02 * tq2 / nt), err=err, cmds=cmds)
    if record: out['trace'] = tr
    return out


def make_policy(theta, n, var):
    ctl = Controller(theta, n, var); return lambda sen, c: ctl(sen, c)


def tests(mk, n=8, nep=40):
    """mk(n) -> a fresh policy for one episode."""
    out = {}; per = int(2.0 / (TICK * 0.002))
    r = [episode(mk(n), 300_000 + s, n, cmds=[0.0, 0.0, 0.0]) for s in range(nep)]; e = np.array([q['err'] for q in r])
    out['still'] = dict(err_first_s=float(e[:, :per // 2].mean()), err_1_2s=float(e[:, per // 2:per].mean()), err_last_s=float(e[:, -per // 2:].mean()),
                        time_to_0_05=float(np.mean([(np.argmax(x < 0.05) if (x < 0.05).any() else len(x)) * TICK * 0.002 for x in e])))
    for c in (-1.0, -0.5, 0.5, 1.0):
        r = [episode(mk(n), 310_000 + s, n, cmds=[c, c, c], start='straight') for s in range(nep // 4)]; e = np.array([q['err'] for q in r])
        out[f'hold_{c:+.1f}'] = dict(err_last_2s=float(e[:, -per:].mean()), time_to_0_1=float(np.mean([(np.argmax(x < 0.1) if (x < 0.1).any() else len(x)) * TICK * 0.002 for x in e])))
    r = [episode(mk(n), 320_000 + s, n) for s in range(nep)]; out['random_cmds'] = dict(score=float(np.mean([q['score'] for q in r])), err=float(np.mean([q['err'].mean() for q in r])))
    out['curl_sym_gap'] = float(np.mean([out['hold_+1.0']['err_last_2s'] - out['hold_-1.0']['err_last_2s'], out['hold_+0.5']['err_last_2s'] - out['hold_-0.5']['err_last_2s']]))
    return out


def baselines():
    passive = lambda n: (lambda sen, c: np.zeros(len(sen)))
    res = dict(passive=tests(passive))
    best = None
    for kp in (1, 2, 4, 8):
        for kd in (0.1, 0.3, 1.0):
            f = pd_policy(kp, kd); f.hand = True; s = np.mean([episode(f, 330_000 + j)['score'] for j in range(20)])
            if best is None or s > best[0]: best = (s, kp, kd)
    f = pd_policy(best[1], best[2]); f.hand = True
    res['pd'] = dict(kp=best[1], kd=best[2], tune_score=float(best[0]), **tests(lambda n: f))
    for n in (12, 16): res[f'pd_n{n}'] = tests(lambda n_: f, n=n)
    json.dump(res, open(f'{HERE}/results/tcell_baselines.json', 'w'), indent=1); print(json.dumps(res, indent=1))


def main():
    seed, var, gens, pop, K, n, tag = int(E('SEED', '1')), E('VAR', 'msg'), int(E('GENS', '300')), int(E('POP', '64')), int(E('K', '4')), int(E('N', '8')), E('TAG', '')
    name = f'tcell_{var}_{seed}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    sigma, lr = 0.1, 0.03; rng = np.random.default_rng(seed + 7100 + (0 if var == 'msg' else 50)); theta = Cell.init(rng); nn = Cell.n
    cfg = dict(seed=seed, var=var, gens=gens, pop=pop, K=K, n=n, H=H, M=M, nparams=nn, ktot=KTOT); print(json.dumps(cfg), flush=True)
    mom, v, b1, b2, hist, t0 = np.zeros(nn), np.zeros(nn), 0.9, 0.999, [], time.time(); ck = f'{HERE}/runs/{name}_last.npz'; g0 = 0
    if os.path.exists(ck):     # resume after a restart of the machine (checkpoint every 10 generations)
        z = np.load(ck, allow_pickle=True); theta, mom, v, g0, hist = z['theta'], z['mom'], z['v'], int(z['gen']), list(z['hist']); rng.bit_generator.state = z['rng'].item(); print('resumed at', g0, flush=True)
    for gen in range(g0, gens + 1):
        if gen % 10 == 0 and gen > g0 - 1:
            np.savez(ck, theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object))
            s = float(np.mean([episode(make_policy(theta, n, var), 100_000 + j, n)['score'] for j in range(20)]))
            if not hist or hist[-1]['gen'] != gen: hist.append(dict(gen=gen, score=s))
            print(f'gen {gen:4d}  score {s:7.3f}  {time.time() - t0:5.0f}s', flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, nn)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([episode(make_policy(th, n, var), gseed + j, n)['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); mom = b1 * mom + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (mom / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, var=var)
    out = {f'n{n}': tests(lambda n_: make_policy(theta, n_, var), n=n)}
    for n2 in (12, 16): out[f'n{n2}'] = tests(lambda n_: make_policy(theta, n_, var), n=n2)
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + json.dumps({k: dict(still=round(q["still"]["err_last_s"], 3), hold1=round(q["hold_+1.0"]["err_last_2s"], 3), holdm1=round(q["hold_-1.0"]["err_last_2s"], 3), rnd=round(q["random_cmds"]["err"], 3)) for k, q in out.items()}) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'baselines': baselines()
    else: main()


def anim(files, path, n=8, cmds=(0.0, 1.0, -0.6), seed=7):
    """Side-by-side GIF: passive, hand PD and each trained cell, same start and commands. files: list of (label, npz or 'passive' / 'pd')."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    bl = json.load(open(f'{HERE}/results/tcell_baselines.json')); runs = []
    for lab, f in files:
        if f == 'passive': pol = lambda sen, c: np.zeros(len(sen))
        elif f == 'pd': pol = pd_policy(bl['pd']['kp'], bl['pd']['kd']); pol.hand = True
        else: z = np.load(f'{HERE}/{f}'); pol = make_policy(z['theta'], n, str(z['var']))
        runs.append((lab, episode(pol, seed, n, cmds=list(cmds), record=True)))
    k = len(runs); fig, axs = plt.subplots(1, k, figsize=(2.4 * k, 3.4)); axs = np.atleast_1d(axs); nt = len(runs[0][1]['trace'])
    # target shape for drawing
    def target(c):
        q = np.full(n, c * KTOT / n); a = np.cumsum(q); sl = tt.LENGTH / n; p = [np.array([0.0, tt.BASEZ])]
        for ak in a: p.append(p[-1] + sl * np.array([-np.sin(ak), -np.cos(ak)]))
        return np.array(p)
    def draw(i):
        for ax, (lab, r) in zip(axs, runs):
            ax.clear(); P, c = r['trace'][i]; T_ = target(c); ax.plot(T_[:, 0], T_[:, 1], '--', color='0.7', lw=1)
            ax.fill_between([-1.7, 1.7], tt.BASEZ + 0.06, tt.BASEZ + 0.2, color='0.3')
            for j in range(n): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=(0.75, 0.35, 0.55), lw=1.5 + 8 * tt.radii(n)[j] / tt.R0, solid_capstyle='round')
            ax.set_xlim(-1.7, 1.7); ax.set_ylim(0.3, tt.BASEZ + 0.2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f'{lab}\ncommand {c:+.1f}   error {r["err"][i]:.2f}', fontsize=7)
    a = FuncAnimation(fig, draw, frames=range(0, nt, 2)); a.save(path, writer=PillowWriter(fps=25)); return path
