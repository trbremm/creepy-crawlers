"""Zig-zag stats of reach controllers. MUSC env picks the tentacle. args: label=npz|hand ..."""
import sys, json, numpy as np, tentskill as ts
n = 8; out = {}
bl = json.load(open(f'{ts.HERE}/results/tskill_baselines.json'))
for a in sys.argv[2:]:
    lab, f = a.split('=')
    Q, A = [], []
    def mk():
        c = ts.HandCtl(bl['reach_hand']['kp'], bl['reach_hand']['kd'], n) if f == 'hand' else ts.CellCtl(np.load(f'{ts.HERE}/{f}')['theta'], n)
        def w(W, *x):
            u, s = c(W, *x); Q.append(W.T.d.qpos[:n].copy()); A.append(u.copy()); return u, s
        return w
    sc = [ts.episode('reach', mk(), 400_000 + s, n)['score'] for s in range(20)]
    Q = np.array(Q); A = np.array(A)
    big = (np.abs(Q[:, :-1]) > 0.05) & (np.abs(Q[:, 1:]) > 0.05)
    flip = ((np.sign(Q[:, :-1]) != np.sign(Q[:, 1:])) & big).sum() / max(1, big.sum())
    r = dict(score=float(np.mean(sc)), flip_share=float(flip), total_bend=float(np.abs(Q).sum(1).mean()), net_bend=float(np.abs(Q.sum(1)).mean()))
    if ts.MUSC: aR, aL = A[:, :n], A[:, n:]; r.update(cocontraction=float(((aR + aL) / 2).mean()), difference=float(np.abs(aR - aL).mean()))
    out[lab] = r; print(lab, json.dumps(r), flush=True)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
