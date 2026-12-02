"""Plug a dot-trained brain (brain_milli.py) into the legged millipede (milli.py) with a food-chasing leg rule (milli_es).
Each step the brain sees the field from the head (eyes, antennae, goal bearing) and outputs a turn in [-1, 1] meaning
turn rate WMAX x turn. That turn rate is converted to the leg rule's steering command through the rule's own measured
turn-rate curve (cmd -> rad/s, measured with constant commands), so the legs are asked for the same turn the dot made.
The brain's speed output is ignored: the legs have no speed command and always walk at full speed.
Boulders become world posts (they block the body); pits swallow the body if its centroid enters one (the dot's rule).
Baseline 'goal': the same legs steered straight at the goal with the food rule's own pursuit law (no obstacle handling).
python brain_legs.py  (env PAIRS 'rule:brain,...', SEEDS 10, T 25) -> results/brain_legs<TAG>.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milli, milli_es, world, brain_milli as B
E = os.environ.get
NS = 3


def turn_curve(th, grid=np.linspace(-1, 1, 9)):
    w = []
    for c in grid:
        o = []
        for s in range(3):
            r = milli_es.rollout(th, s, ns=NS, steps=100, cmd=float(c), stiff=True, record=True); h = np.unwrap([a[1] for a in r['trace']])
            o.append((h[-1] - h[20]) / (milli.DT * 79))
        w.append(np.mean(o))
    return grid, np.array(w)


def episode(th, brain, bth, course, seed, T=25.0, curve=None, record=False):
    bo, pi, goal = B.field(course, np.random.default_rng(seed))
    env = milli.Millipede(NS); env.stiff = True; env.world = world.World(posts=bo)
    leg, sb, bend, body = env.reset(int(seed)); ctrl = milli_es.SegVolume(); ctrl.reset(th, np.random.default_rng(int(seed) + 1), env)
    d0 = np.linalg.norm(goal - env.centroid()); fell = reached = False; pressed = 0.0; tr = []
    for t in range(int(T / milli.DT)):
        p = env.pos[None]; hd = np.array([env.th])
        if brain is None:
            cmd = float(np.clip(milli_es.wrap(np.arctan2(goal[1] - env.pos[1], goal[0] - env.pos[0]) - env.th) / milli_es.FOOD_K, -1, 1))
        else:
            eb, ep, an, gs = B.senses(p, hd, bo, pi, goal); turn, _ = brain.act(bth[None], eb, ep, an, gs)
            g, w = curve; cmd = float(np.interp(B.WMAX * turn[0], w, g))
        la, ba = ctrl.act(leg, bend, cmd); leg, sb, bend, body, info = env.step(la, ba)
        c = env.centroid()
        if len(bo): pressed += milli.DT * bool((world.World(posts=bo).contact(env.to_world(env.shape()[0]))[0] > 1e-3).any())
        if record: tr.append((env.pos.copy(), env.th, c.copy()))
        if len(pi) and (((c - pi[:, :2]) ** 2).sum(1) < pi[:, 2] ** 2).any(): fell = True; break
        if np.linalg.norm(goal - c) < 1.0: reached = True; break
    out = dict(progress=float(d0 - np.linalg.norm(goal - c)), fell=fell, reached=reached, pressed=pressed, time=(t + 1) * milli.DT)
    if record: out.update(trace=tr, field=(bo, pi, goal))
    return out


def main():
    import multiprocessing as mp
    pairs = [q.split(':') for q in E('PAIRS', 'milli_stiff_1_food_torch:brain_retina_1,milli_stiff_2_food_torch:brain_retina_2,milli_stiff_3_food_torch:brain_retina_3,'
             'milli_stiff_1_food_torch:brain_mlp_1,milli_stiff_2_food_torch:brain_mlp_2,milli_stiff_3_food_torch:brain_mlp_3,'
             'milli_stiff_1_food_torch:goal,milli_stiff_2_food_torch:goal,milli_stiff_3_food_torch:goal').split(',')]
    seeds, T, courses = range(300_000, 300_000 + int(E('SEEDS', '10'))), float(E('T', '25')), ['boulders', 'pits', 'mixed', 'wall', 'all']
    curves = {}
    for r, _ in pairs:
        if r not in curves: curves[r] = turn_curve(np.load(f'{HERE}/runs/{r}.npz')['theta']); print(r, 'turn rate at cmd -1..1:', np.round(curves[r][1], 2), flush=True)
    jobs = [(r, b, c, s) for r, b in pairs for c in courses for s in seeds]
    with mp.Pool(int(E('WORKERS', '4'))) as pool: res = pool.map(_job, [(j, curves[j[0]]) for j in jobs])
    out = {}
    for (r, b, c, s), q in zip(jobs, res): out.setdefault(f'{r}|{b}', {}).setdefault(c, []).append(q)
    summ = {k: {c: dict(progress=float(np.mean([q['progress'] for q in v])), reached=float(np.mean([q['reached'] for q in v])),
                        fell=float(np.mean([q['fell'] for q in v])), pressed=float(np.mean([q['pressed'] for q in v])), n=len(v)) for c, v in d.items()} for k, d in out.items()}
    for k, d in summ.items(): print(k, '; '.join(f"{c} {q['progress']:.1f} m reached {q['reached']:.0%} fell {q['fell']:.0%} pressed {q['pressed']:.1f}s" for c, q in d.items()), flush=True)
    name = f"{HERE}/results/brain_legs{E('TAG', '')}.json"
    json.dump(dict(config=dict(pairs=pairs, seeds=len(seeds), T=T, ns=NS, wmax=B.WMAX), curves={r: [c[0].tolist(), c[1].tolist()] for r, c in curves.items()}, summary=summ), open(name, 'w'), indent=1)


def _job(a):
    (r, b, c, s), curve = a; th = np.load(f'{HERE}/runs/{r}.npz')['theta']
    if b == 'goal': br, bth = None, None
    else: z = np.load(f'{HERE}/runs/{b}.npz'); br, bth = B.make(str(z['kind'])), z['theta']
    q = episode(th, br, bth, c, s, curve=curve); return q


if __name__ == '__main__':
    main()
