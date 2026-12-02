import sys, json, numpy as np
W='/mnt/user-data/uploads/volumetric-networks/walk'; sys.path.insert(0, W)
import crawl, crawl_target as ct
out = {}
for name, kind, legs, bd, dead in [('target_legg_6_3','legg',6,135,()), ('target_legg_6_3','legg',12,-90,(4,)), ('target_leg_6_3','leg',6,180,())]:
    th = np.load(f'{W}/runs/{name}.npz')['theta']; ctrl = ct.make(kind, legs)
    env = crawl.Crawler(legs); env.alive[list(dead)] = False; leg, body = env.reset(7); a0 = env.a.copy()
    ctrl.reset(th, np.random.default_rng(8), env); phi0 = ctrl.phi.copy(); T = 40 * np.array([np.cos(np.deg2rad(bd)), np.sin(np.deg2rad(bd))]); tr = []
    for t in range(300):
        d = T - env.pos; b = ct.wrap(np.arctan2(d[1], d[0]) - env.th); cmd = float(np.clip(b / (np.pi / 2), -1, 1))
        leg, body, info = env.step(ctrl.act(leg, body, cmd))
        if t % 50 == 49: tr.append([float(env.pos[0]), float(env.pos[1]), float(env.th)])
    out[f'{name}|{legs}|{bd}|{dead}'] = dict(theta=th.tolist(), kind=kind, legs=legs, dead=list(dead), a0=a0.tolist(), phi0=phi0.tolist(), T=T.tolist(), trace=tr)
    print(name, legs, bd, tr[-1], 'gain', 40 - np.hypot(*(T - env.pos)))
json.dump(out, open('ref2.json', 'w'))
