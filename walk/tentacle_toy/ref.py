import sys, json, numpy as np, mujoco; sys.path.insert(0, '.')
import tentacle as tt, tentskill as ts
out = {}
for n in (8, 16):
    th = np.load('tskill_reach_3.npz')['theta']; W = ts.World('reach', 400_001, n); T = W.T
    q0, v0 = T.d.qpos[:n].tolist(), T.d.qvel[:n].tolist(); ctl = ts.CellCtl(th, n); tips = []
    for t in range(int(ts.SECS / ts.DTT)):
        tgt = W.target(t); own, nerve, loc, P = W.senses(tgt, 0.0); u, s = ctl(W, own, nerve, loc, P, t); T.step(u, s, ts.TICK); tips.append(T.points()[-1].tolist())
    out[n] = dict(xml=tt.xml(n, floor=False), q0=q0, v0=v0, targets=[x.tolist() for x in W.targets], tips=tips)
json.dump(dict(theta=np.load('tskill_reach_3.npz')['theta'].tolist(), runs=out), open('ref.json', 'w'))
print('done', [len(out[n]['tips']) for n in out], out[8]['tips'][-1])
