import os, sys, json, numpy as np
os.environ['BELLYSCALE'] = '1'
W='/mnt/user-data/uploads/volumetric-networks/walk'; sys.path.insert(0, W)
import crawl, crawl_es, chain
out = {}
for N in (4, 12, 24):
    th = np.load(f'{W}/runs/scale_leg_{N}_2_tune.npz')['theta']; ctrl = crawl_es.make('leg', N)
    env = crawl.Crawler(N); leg, body = env.reset(5); a0 = env.a.copy(); ctrl.reset(th, np.random.default_rng(6), env); phi0 = ctrl.phi.copy(); tr = []
    for t in range(300):
        leg, body, info = env.step(ctrl.act(leg, body)) if 'cmd' not in ctrl.act.__code__.co_varnames else env.step(ctrl.act(leg, body))
        if t % 50 == 49: tr.append([float(env.pos[0]), float(env.pos[1]), float(env.th)])
    out[f'leg{N}'] = dict(theta=th.tolist(), n=N, a0=a0.tolist(), phi0=phi0.tolist(), trace=tr, dist=float(env.pos[0]))
    print(N, 'x after 6 s', env.pos[0])
json.dump(out, open('ref5.json', 'w'))
