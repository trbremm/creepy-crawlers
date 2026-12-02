import sys, json, numpy as np
sys.path.insert(0, '/mnt/user-data/uploads/volumetric-networks/walk')
import crawl, crawl_es, chain
out = {}
for name, kind, legs, dead in [('crawl_leg3_6_2_mb','leg3',6,()), ('crawl_leg3_6_2_mb','leg3',4,()), ('crawl_leg3_6_2_mb','leg3',12,(3,)), ('crawl_leg_6_1_mix_g300','leg',8,())]:
    th = np.load(f'/mnt/user-data/uploads/volumetric-networks/walk/runs/{name}.npz')['theta']
    env = crawl.Crawler(legs); env.alive[list(dead)] = False; leg, body = env.reset(7); a0 = env.a.copy()
    ctrl = crawl_es.make(kind, legs); ctrl.reset(th, np.random.default_rng(8), env); phi0 = ctrl.phi.copy(); tr = []
    for t in range(300):
        leg, body, info = env.step(ctrl.act(leg, body, 0.0))
        if t % 50 == 49: tr.append([float(env.pos[0]), float(env.pos[1]), float(env.th)])
    out[f'{name}|{legs}|{dead}'] = dict(theta=th.tolist(), kind=kind, legs=legs, dead=list(dead), a0=a0.tolist(), phi0=phi0.tolist(), trace=tr)
for name, body in [('chain_seg_mix_12_2','snake'), ('chain_seg_mix_12_2','worm'), ('chain_seg_snake_12_2','snake')]:
    th = np.load(f'/mnt/user-data/uploads/volumetric-networks/walk/runs/{name}.npz')['theta']
    env = chain.Chain(12, body); o = env.reset(7); b0 = env.b.copy(); ctrl = chain.SegRule(); ctrl.reset(th, np.random.default_rng(8), env); phi0 = ctrl.phi.copy(); tr = []
    for t in range(300):
        o = env.step(ctrl.act(o))
        if t % 50 == 49: c = env.centre(); tr.append([float(c[0]), float(c[1]), float(env.th)])
    out[f'{name}|{body}'] = dict(theta=th.tolist(), body=body, b0=b0.tolist(), phi0=phi0.tolist(), trace=tr)
json.dump(out, open('ref.json', 'w'))
for k, v in out.items(): print(k, v['trace'][-1])
