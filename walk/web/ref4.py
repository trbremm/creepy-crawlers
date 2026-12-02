import sys, json, numpy as np
W='/mnt/user-data/uploads/volumetric-networks/walk'; sys.path.insert(0, W)
import crawl, crawl_flee as cf
from crawl_target import wrap
out = {}
for sd, seed, bear in [(2, 200001, 0.7), (1, 200013, -2.0)]:
    th = np.load(f'{W}/runs/flee_legf_6_{sd}_ft.npz')['theta']; ctrl = cf.LegFlee()
    env = crawl.Crawler(6); leg, body = env.reset(seed); a0 = env.a.copy(); ctrl.reset(th, np.random.default_rng(seed + 1), env); phi0 = ctrl.phi.copy()
    T = 40 * np.array([np.cos(bear), np.sin(bear)]); r2 = np.random.default_rng(seed + 3); a, d0 = r2.uniform(-np.pi, np.pi), r2.uniform(8, 14); X = d0 * np.array([np.cos(a), np.sin(a)]); X0 = X.copy(); tr = []
    for t in range(400):
        d = T - env.pos; cmd = float(np.clip(wrap(np.arctan2(d[1], d[0]) - env.th) / (np.pi / 2), -1, 1))
        e = X - env.pos; dist = float(np.hypot(*e)); b = np.arctan2(e[1], e[0]) - env.th; near = float(np.clip(1 - dist / 15, 0, 1))
        leg, body, info = env.step(ctrl.act(leg, body, cmd, (np.sin(b) * near, np.cos(b) * near)))
        e = env.pos - X; dist = float(np.hypot(*e)); X = X + e / max(dist, 1e-9) * min(3.5 * crawl.DT, dist)
        if t % 50 == 49: tr.append([float(env.pos[0]), float(env.pos[1]), float(env.th)])
        if np.hypot(*(env.pos - X)) < 1.5: break
    out[f'{sd}_{seed}'] = dict(theta=th.tolist(), a0=a0.tolist(), phi0=phi0.tolist(), T=T.tolist(), X0=X0.tolist(), trace=tr, steps=t + 1)
json.dump(out, open('ref4.json', 'w'))
