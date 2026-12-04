"""Curiosity ladder for the hanging tentacle (owner 2026-12-04 20:47-21:00: "reward interacting with movable objects", "grabbing is
navigation!", "feeling the object creates a map"; ladder: 1 notice what stands out, 2 map the shape by touch, 3 grab, 4 bring it to the
mouth; 21:00 "They get reward by time if contact exploring the novel object").

Stage 1, notice (SKILL=notice): 0-3 loose objects drift slowly past the hanging arm (gravity compensated: pushed, never dropped; light or
heavy, 4-8 cm), sometimes a plain fixed wall beside it, sometimes nothing. Reward = time in contact with an object, worn down by
familiarity: each object's novelty starts at 1 and fades while it is touched (time constant TAU_NOV), so the arm earns most by
touching something new, and touching the wall or itself pays nothing. Small pull of the tip towards what the eye flags; small effort cost.
Score = sum over ticks of novelty of each touched object * dt / TAU_NOV - 0.1 mean tip-to-flagged distance / L - 0.01 mean activation^2.

Senses (same cell as tentskill.py, muscle pairs, eye at the base: EYE=1, so segments do not see; LAD=1 adds 4 own senses):
  own (6) as tentskill + a fading trace of object contact on this segment (TAU_TR) + the arm's touch map pooled from every segment:
  mean of touch * (segment x, z from the base) / L and mean touch (the same for every cell);
  nerve: the eye at the base: the object it flags (most novel, then nearest the tip), from the base and from the tip, and 1 if any.
Starts from the eye-at-the-base reach cells (runs/tskill_reach_<seed>_musc_h19_eye.npz), padded with zero weights for the new senses.
  SKILL=notice SEED=1 python tentlad.py ; NOHAB=1 (no habituation, control) ; TIPONLY=1 (touch map and trace from the tip only)"""
import os, sys, json, time
for _k, _v in dict(MUSC='1', EYE='1', H='19', HUB='0', LAD='1').items(): os.environ.setdefault(_k, _v)
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
import tentskill as ts
E = os.environ.get
L, DTT, TICK, SECS = tt.LENGTH, ts.DTT, ts.TICK, 6.0
TAU_NOV, TAU_TR = 1.5, 2.0
NOHAB, TIPONLY = int(E('NOHAB', '0')), int(E('TIPONLY', '0'))


class LWorld:
    def __init__(self, seed, n=8, nobj=None):
        rng = np.random.default_rng(int(seed)); self.n = n
        k = int(nobj if nobj is not None else rng.choice([0, 1, 2, 3], p=[0.2, 0.3, 0.3, 0.2])); food = []; vel = []
        for _ in range(k):
            p = ts.sample_target(rng, n); p[1] = max(p[1], 0.35); r = rng.uniform(0.04, 0.08); m = rng.choice([0.05, 0.3])
            v = np.array([rng.uniform(0.05, 0.15) * rng.choice([-1, 1]), rng.uniform(-0.03, 0.03)]); p0 = p - v * SECS / 2   # passes p mid-episode
            food.append((p0[0], p0[1], r, m)); vel.append(v)
        self.wall = float(rng.choice([-1, 1]) * rng.uniform(0.5, 0.9)) if rng.random() < 0.6 else None
        self.T = T = tt.Tentacle(n, muscles=True, floor=True, food=food or None, drift=True, wall=self.wall); self.k = k; self.r = [f[2] for f in food]
        self.fb = [mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_BODY, f'f{i}') for i in range(k)]
        self.fg = {mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, f'fg{i}'): i for i in range(k)}
        self.wg = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'wall') if self.wall is not None else -2
        self.gidx = {g: j for j, g in enumerate(T.gid)}
        for _ in range(20):
            q0 = rng.normal(0, 0.05, n) * 8 / n; T.reset(q0)
            if not any((c.geom1 in self.gidx and (c.geom2 in self.fg or c.geom2 == self.wg)) or (c.geom2 in self.gidx and (c.geom1 in self.fg or c.geom1 == self.wg)) for c in T.d.contact[:T.d.ncon]): break
        for i, v in enumerate(vel):
            ja = T.m.jnt_dofadr[T.m.body_jntadr[self.fb[i]]]; T.d.qvel[ja:ja + 3] = [v[0], 0.0, v[1]]
        mujoco.mj_forward(T.m, T.d); self.nov = np.ones(k); self.trace = np.zeros(n)

    def objpos(self): return np.array([self.T.d.xpos[b][[0, 2]] for b in self.fb]).reshape(-1, 2)

    def contacts(self):
        """C[segment, object] in contact; wallc[segment]"""
        C = np.zeros((self.n, self.k), bool); wc = np.zeros(self.n, bool)
        for c in self.T.d.contact[:self.T.d.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if a in self.gidx:
                    if b in self.fg: C[self.gidx[a], self.fg[b]] = True
                    elif b == self.wg: wc[self.gidx[a]] = True
        return C, wc

    def flagged(self, P):
        if self.k == 0: return None
        O = self.objpos(); d = np.hypot(*(O - P[-1]).T) / L
        return O[int(np.argmax(self.nov - 0.3 * d))]

    def senses(self, P):
        T, n = self.T, self.n; q, v = T.d.qpos[:n], T.d.qvel[:n]; a = np.cumsum(q)
        touch = np.zeros(n) if T.d.ncon == 0 else np.tanh(T.touch() / 5); suck = (T.d.ctrl[T.na:T.na + n] > 0.5).astype(float)
        c = touch.copy(); tr = self.trace.copy()
        if TIPONLY: c[:-1] = 0.0; tr[:-1] = 0.0
        mid = (P[:-1] + P[1:]) / 2; pool = [np.mean(c * mid[:, 0]) / L, np.mean(c * (mid[:, 1] - tt.BASEZ)) / L, c.mean()]
        own = np.concatenate([np.stack([q / tt.JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), touch, suck, tr], 1), np.repeat(np.array(pool)[None], n, 0)], 1)
        tgt = self.flagged(P)
        nerve = np.zeros(5) if tgt is None else np.array([tgt[0] / L, (tgt[1] - tt.BASEZ) / L, (P[-1, 0] - tgt[0]) / L, (P[-1, 1] - tgt[1]) / L, 1.0])
        return own, nerve, np.zeros((n, 2)), P, tgt


def episode(ctl, seed, n=8, record=False, nobj=None):
    W = LWorld(seed, n, nobj); T = W.T; nt = int(SECS / DTT); rew = 0.0; dist = []; e2 = 0.0; tr = []
    objt = np.zeros(nt, bool); wallt = np.zeros(nt, bool); touched = np.zeros(W.k, bool); qv = 0.0; P = T.points()
    for t in range(nt):
        own, nerve, loc, _, tgt = W.senses(P); u, s = ctl(W, own, nerve, loc, P, t)
        T.step(u, s, TICK); P = T.points(); C, wc = W.contacts(); on = C.any(0)
        rew += float((W.nov * on).sum()) * DTT
        if not NOHAB: W.nov = W.nov * np.where(on, np.exp(-DTT / TAU_NOV), 1.0)
        W.trace = np.minimum(1.0, W.trace * np.exp(-DTT / TAU_TR) + C.any(1))
        objt[t] = on.any(); wallt[t] = wc.any(); touched |= on; e2 += np.mean(u ** 2); qv += np.abs(T.d.qvel[:n]).mean()
        if tgt is not None: dist.append(np.hypot(*(P[-1] - tgt)))
        if record: tr.append((P.copy(), W.objpos().copy(), np.array(W.r), s.copy(), None if tgt is None else tgt.copy(), W.nov.copy()))
    score = rew / TAU_NOV - 0.1 * (np.mean(dist) / L if dist else 0.0) - 0.01 * e2 / nt
    out = dict(score=float(score), k=W.k, objt=objt, wallt=wallt, touched=touched, qv=qv / nt, wall=W.wall)
    if record: out['trace'] = tr
    return out


def tests(mk, n=8, nep=60):
    r = [episode(mk(n), 500_000 + s, n) for s in range(nep)]; withobj = [q for q in r if q['k'] > 0]; none = [q for q in r if q['k'] == 0]
    ot = sum(q['objt'].sum() for q in r); wt = sum(q['wallt'].sum() for q in r)
    return dict(score=float(np.mean([q['score'] for q in r])), n=nep,
                objects_touched=float(np.mean(np.concatenate([q['touched'] for q in withobj]))) if withobj else None,
                time_on_objects=float(np.mean([q['objt'].mean() for q in withobj])) if withobj else None,
                share_of_contact_on_objects=float(ot / max(1, ot + wt)),
                time_on_wall_when_present=float(np.mean([q['wallt'].mean() for q in r if q['wall'] is not None])),
                motion_with_objects=float(np.mean([q['qv'] for q in withobj])) if withobj else None,
                motion_with_nothing=float(np.mean([q['qv'] for q in none])) if none else None)


def main():
    seed, gens, pop, K, n, tag = int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64')), int(E('K', '3')), int(E('N', '8')), E('TAG', '')
    name = f'tlad_notice_{seed}{"_nohab" if NOHAB else ""}{"_tiponly" if TIPONLY else ""}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    sigma, lr = 0.1, 0.03; rng = np.random.default_rng(seed + 9100 + (7 if tag else 0))
    init = E('INIT', f'runs/tskill_reach_{seed}_musc_h19_eye.npz'); theta = np.load(f'{HERE}/{init}')['theta'].copy()
    nn = ts.Cell.n
    if len(theta) != nn: theta = ts.pad_rt(theta)
    cfg = dict(skill='notice', nohab=NOHAB, tiponly=TIPONLY, seed=seed, gens=gens, pop=pop, K=K, n=n, H=ts.H, nparams=nn, init=init); print(json.dumps(cfg), flush=True)
    mom, v, b1, b2, hist, t0 = np.zeros(nn), np.zeros(nn), 0.9, 0.999, [], time.time(); ck = f'{HERE}/runs/{name}_last.npz'; g0 = 0
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); theta, mom, v, g0, hist = z['theta'], z['mom'], z['v'], int(z['gen']), list(z['hist']); rng.bit_generator.state = z['rng'].item(); print('resumed at', g0, flush=True)
    for gen in range(g0, gens + 1):
        if gen % 10 == 0:
            np.savez(ck, theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object))
            s = float(np.mean([episode(ts.CellCtl(theta, n), 100_000 + j, n)['score'] for j in range(16)]))
            if not hist or hist[-1]['gen'] != gen: hist.append(dict(gen=gen, score=s))
            print(f'gen {gen:4d}  score {s:7.3f}  {time.time() - t0:5.0f}s', flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, nn)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([episode(ts.CellCtl(th, n), gseed + j, n)['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); mom = b1 * mom + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (mom / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta)
    th0 = np.load(f'{HERE}/{init}')['theta']; th0 = ts.pad_rt(th0) if len(th0) != nn else th0
    out = {'n8': tests(lambda n_: ts.CellCtl(theta, n_), n=n), 'n16': tests(lambda n_: ts.CellCtl(theta, n_), n=16),
           'start_cell_n8': tests(lambda n_: ts.CellCtl(th0, n_), n=n), 'passive_n8': tests(lambda n_: (lambda *a: (np.zeros(2 * n_), np.zeros(n_))), n=n)}
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + json.dumps(out) + f'; {time.time() - t0:.0f}s', flush=True)


def anim(runs, path, n=8, seed=500_004, nobj=None):
    """runs: list of (label, npz | 'passive'). Side view GIF: objects (green, paler as they become familiar), wall, the eye's flag."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    R = []
    for lab, f in runs:
        c = (lambda *a: (np.zeros(2 * n), np.zeros(n))) if f == 'passive' else ts.CellCtl(np.load(f'{HERE}/{f}')['theta'], n)
        R.append((lab, episode(c, seed, n, record=True, nobj=nobj)))
    k = len(R); fig, axs = plt.subplots(1, k, figsize=(3.0 * k, 3.4)); axs = np.atleast_1d(axs); nt = len(R[0][1]['trace'])
    def draw(i):
        for ax, (lab, r) in zip(axs, R):
            ax.clear(); P, O, rr, s, tgt, nov = r['trace'][i]; ax.fill_between([-1.8, 1.8], tt.BASEZ + 0.06, tt.BASEZ + 0.2, color='0.3')
            if r['wall'] is not None: ax.add_patch(plt.Rectangle((r['wall'] - 0.05, 0), 0.1, 2.4, color='0.6'))
            for o, rad, nv in zip(O, rr, nov): ax.add_patch(plt.Circle(o, rad, color=(0.3 + 0.5 * (1 - nv), 0.7, 0.3 + 0.5 * (1 - nv))))
            if tgt is not None: ax.plot(*tgt, '+', color='k', ms=8)
            for j in range(n): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=(0.55, 0.2, 0.75) if s[j] > 0.5 else (0.75, 0.35, 0.55), lw=1.5 + 8 * tt.radii(n)[j] / tt.R0, solid_capstyle='round')
            ax.set_xlim(-1.8, 1.8); ax.set_ylim(0, tt.BASEZ + 0.2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f'{lab}\nt {i * DTT:.1f} s   on objects {100 * r["objt"][:i + 1].mean():.0f}% of the time', fontsize=7)
    a = FuncAnimation(fig, draw, frames=range(0, nt, 2)); a.save(path, writer=PillowWriter(fps=25)); return path


if __name__ == '__main__': main()
