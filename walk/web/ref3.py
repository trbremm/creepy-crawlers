import sys, json, numpy as np
W='/mnt/user-data/uploads/volumetric-networks/walk'; sys.path.insert(0, W)
import crawl, crawl_obst as co, brain as B
from crawl_target import LegGain
out = {}
for bi, ls, seed, bd, n in [(2, 1, 300008, 0.0, 6), (1, 3, 300003, 2.0, 6), (3, 2, 300005, -1.5, 12)]:
    th = np.load(f'{W}/runs/brain_{bi}.npz')['theta']; legs = np.load(f'{W}/runs/target_legg_6_{ls}.npz')['theta']; br = B.Brain(6)
    T = 40 * np.array([np.cos(bd), np.sin(bd)]); obs = co.field(np.random.default_rng(seed + 2), T, 30)
    env = crawl.Crawler(n); leg, body = env.reset(seed); a0 = env.a.copy(); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(seed + 1), env); phi0 = ctrl.phi.copy()
    pos, tr, touch = np.zeros(2), [], 0
    for t in range(300):
        u = br.act(th, B.senses(env.pos, env.th, T, obs)); leg, body, info = env.step(ctrl.act(leg, body, u))
        p, hit = B.push_out(env.pos, obs); env.pos = p; touch += hit
        if t % 50 == 49: tr.append([float(env.pos[0]), float(env.pos[1]), float(env.th)])
    out[f'b{bi}l{ls}s{seed}n{n}'] = dict(brain=th.tolist(), legs=legs.tolist(), n=n, a0=a0.tolist(), phi0=phi0.tolist(), T=T.tolist(), obs=obs.tolist(), trace=tr, touch=touch)
    print(bi, ls, seed, 'gain', 40 - np.hypot(*(T - env.pos)), 'touch', touch / 300)
json.dump(out, open('ref3.json', 'w'))
