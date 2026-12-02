"""GIF: the dot brain and the same brain driving the legged millipede on one field, side by side (plus goal-only legs).
python brain_milli_anim.py  (env BRAIN brain_retina_3, RULE milli_stiff_3_food_torch, COURSE all, SEED 300000) -> results/brain_<...>.gif"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import brain_milli as B, brain_legs as L, milli
E = os.environ.get
bn, rn, course, seed = E('BRAIN', 'brain_retina_3'), E('RULE', 'milli_stiff_3_food_torch'), E('COURSE', 'all'), int(E('SEED', '300000'))
z = np.load(f'{HERE}/runs/{bn}.npz'); br = B.make(str(z['kind'])); th = np.load(f'{HERE}/runs/{rn}.npz')['theta']
bo, pi, goal = B.field(course, np.random.default_rng(seed))
_, fl, _, dtr = B.run(br, z['theta'][None], bo, pi, goal, steps=500, record=True)
cv = L.turn_curve(th); leg = L.episode(th, br, z['theta'], course, seed, curve=cv, record=True); gol = L.episode(th, None, None, course, seed, curve=cv, record=True)
fig, axs = plt.subplots(3, 1, figsize=(8, 11))
titles = [f'dot brain ({bn}); grey = boulders, black = pits', f'same brain driving legs ({rn})', 'legs steered straight at the goal (no brain)']
outs = [None, leg, gol]
for ax, t in zip(axs, titles):
    for x, y, r in bo: ax.add_patch(plt.Circle((x, y), r, color='0.45'))
    for x, y, r in pi: ax.add_patch(plt.Circle((x, y), r, color='k', alpha=0.85))
    ax.plot(*goal, 'g*', ms=14); ax.set_xlim(-2, 42); ax.set_ylim(-13, 13); ax.set_aspect('equal'); ax.set_title(t, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
dot, = axs[0].plot([], [], 'o', color='tab:red', ms=7); dpath, = axs[0].plot([], [], '-', color='tab:red', lw=1)
lines = []
for ax, o, col in ((axs[1], leg, 'tab:blue'), (axs[2], gol, 'tab:orange')):
    lines.append((ax.plot([], [], '-', color=col, lw=4, solid_capstyle='round')[0], ax.plot([], [], '-', color=col, lw=1)[0], ax.text(0, 11, '', fontsize=9), o))
dxy = np.array([a[0][0] for a in dtr]); stride = 2; n = max(len(dtr) * B.DTB, max(len(leg['trace']), len(gol['trace'])) * milli.DT); frames = int(n / (stride * B.DTB)) + 10
for _, _, tx, o in lines: pass


def upd(f):
    t = f * stride * B.DTB; i = min(int(t / B.DTB), len(dtr) - 1); dot.set_data([dxy[i, 0]], [dxy[i, 1]]); dpath.set_data(dxy[:i + 1, 0], dxy[:i + 1, 1])
    for body, path, tx, o in lines:
        tr = o['trace']; k = min(int(t / milli.DT), len(tr) - 1); c = np.array([a[2] for a in tr[:k + 1]]); p, h = tr[k][0], tr[k][1]
        tail = p - 2.4 * np.array([np.cos(h), np.sin(h)]); body.set_data([tail[0], p[0]], [tail[1], p[1]]); path.set_data(c[:, 0], c[:, 1])
        if k == len(tr) - 1: tx.set_text('REACHED' if o['reached'] else ('FELL IN' if o['fell'] else 'time up'))
    return []


FuncAnimation(fig, upd, frames=frames).save(f'{HERE}/results/brain_{course}_{seed}_{bn}.gif', writer=PillowWriter(fps=12))
print('saved', leg['reached'], gol['reached'], gol['fell'])
