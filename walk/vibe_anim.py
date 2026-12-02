"""GIF: the same forage-and-predator episode for two vibe brains side by side (default eyes-only vs vibration MLP).
python vibe_anim.py (env A vibe_eyes_2, B vibe_mlp_1_norm, SEED: episode seed; default = first test seed where A is caught and B is not)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import vibe
E = os.environ.get
names = [E('A', 'vibe_eyes_2'), E('B', 'vibe_mlp_1_norm')]
br = []
for n in names: z = np.load(f'{HERE}/runs/{n}.npz'); br.append((vibe.make(str(z['kind'])), z['theta']))
seed = E('SEED')
if seed is None:
    for s in range(200_000, 200_100):
        a = vibe.run(br[0][0], br[0][1][None], *vibe.setup(np.random.default_rng(s), 1)); b = vibe.run(br[1][0], br[1][1][None], *vibe.setup(np.random.default_rng(s), 1))
        if a[1][0] and not b[1][0]: seed = s; break
seed = int(seed); runs = [vibe.run(b, t[None], *vibe.setup(np.random.default_rng(seed), 1), record=True) for b, t in br]
fig, axs = plt.subplots(1, 2, figsize=(11, 5.6)); arts = []
for ax, n, r in zip(axs, names, runs):
    P = np.array([q[0][0] for q in r[3]]); TP = np.array([q[2][0] for q in r[3]]); allp = np.r_[P, TP]
    lo, hi = allp.min(0) - 3, allp.max(0) + 3; span = max(hi - lo); c = (lo + hi) / 2
    ax.set_xlim(c[0] - span / 2, c[0] + span / 2); ax.set_ylim(c[1] - span / 2, c[1] + span / 2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{n}: {'with' if 'eyes' not in n else 'no'} floor vibration sense\nfood eaten {r[0][0]}, {'CAUGHT at %.1f s' % r[2][0] if r[1][0] else 'not caught'}", fontsize=9)
    arts.append(dict(path=ax.plot([], [], '-', color='tab:blue', lw=1)[0], body=ax.plot([], [], '-', color='tab:blue', lw=5, solid_capstyle='round')[0],
                     thr=ax.plot([], [], 'o', color='tab:red', ms=9)[0], tpath=ax.plot([], [], ':', color='tab:red', lw=1)[0], food=ax.plot([], [], 'g*', ms=12)[0],
                     feet=ax.scatter(np.zeros(6), np.zeros(6), s=np.zeros(6), color='orange', alpha=0.8, zorder=5), tx=ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=9), r=r))


def upd(f):
    for a in arts:
        tr = a['r'][3]; k = min(f * 2, len(tr) - 1); p, hd, tp, tg, al, alarm, vib = [q[0] if q is not None else None for q in tr[k]]
        P = np.array([q[0][0] for q in tr[:k + 1]]); T = np.array([q[2][0] for q in tr[:k + 1]])
        a['path'].set_data(P[:, 0], P[:, 1]); a['tpath'].set_data(T[:, 0], T[:, 1]); a['thr'].set_data([tp[0]], [tp[1]]); a['food'].set_data([tg[0]], [tg[1]])
        d = np.array([np.cos(hd), np.sin(hd)]); a['body'].set_data([p[0] - 1.2 * d[0], p[0] + 1.2 * d[0]], [p[1] - 1.2 * d[1], p[1] + 1.2 * d[1]])
        fw = p + vibe.FEET[:, :1] * d + vibe.FEET[:, 1:] * np.array([-d[1], d[0]]); a['feet'].set_offsets(fw); a['feet'].set_sizes(600 * vib)
        a['tx'].set_text(f't = {k * vibe.DTB:4.1f} s' + ('' if al else '  caught'))
    return []


FuncAnimation(fig, upd, frames=int(vibe.T_EP / vibe.DTB / 2) + 1).save(f'{HERE}/results/vibe_{names[0]}_vs_{names[1]}_{seed}.gif', writer=PillowWriter(fps=15))
print('seed', seed)
