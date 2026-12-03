"""Animate the combined creature (creature.py) on legs:  python creature_anim.py [brain seed 1] [leg set 1] [world seed] [seconds 30] [mode switch|blend]
-> results/creature_b<seed>_legs<set>_s<world>_<mode>.gif. Camera follows the body.
Green dots = food, grey discs = obstacles, red triangle = predator, purple note = the chirping mate, orange glow = warm spot,
yellow dotted line = scent trail (a cache at each end). The label says which skill brain is driving; the body takes that skill's colour."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, creature as C
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
COL = dict(seek='#2ca02c', avoid='#7f7f7f', flee='#d62728', listen='#9467bd', trail='#bcbd22', warm='#ff7f0e', blend='#333333')


def animate(bseed=1, legset=1, seed=300_000, secs=30, mode='switch', every=4, half=16.0):
    B = C.load(bseed); legs = np.load(f'{HERE}/runs/target_legg_6_{legset}.npz')['theta']
    r = C.run(B, seed, mode=mode, body='legs', legs=legs, secs=secs, record=True); tr, env, obs, warm = r['trace'][::every], r['env'], r['obs'], r['warm']
    fig, ax = plt.subplots(figsize=(6.4, 6.4)); fig.subplots_adjust(0, 0, 1, 1); P = np.array([t[0] for t in tr]); cm = plt.get_cmap('hsv')

    def draw(k):
        pos, th, u, act, food, X, mate, pts, hunger, cold, hit, feet, grip, phi = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        ax.clear(); ax.set_xlim(pos[0] - half, pos[0] + half); ax.set_ylim(pos[1] - half, pos[1] + half); ax.set_aspect('equal'); ax.axis('off')
        for rad, al in ((12, .08), (7, .12), (3, .25)): ax.add_patch(plt.Circle(warm, rad, color='#ff7f0e', alpha=al, lw=0))
        ax.plot(pts[:, 0], pts[:, 1], ':', color='#bcbd22', lw=3); ax.scatter(pts[[0, -1], 0], pts[[0, -1], 1], s=160, marker='s', color='#bcbd22', zorder=3)
        for x, y, rad in obs: ax.add_patch(plt.Circle((x, y), rad, color='#999999'))
        ax.scatter(food[:, 0], food[:, 1], s=60, color='#2ca02c', zorder=3); ax.scatter(*mate, s=220, marker='$♪$', color='#9467bd', zorder=4)
        ax.scatter(*X, s=260, marker='^', color='#d62728', zorder=5); ax.plot(P[:k + 1, 0], P[:k + 1, 1], color='#bbbbbb', lw=1.2)
        col = COL['blend'] if mode == 'blend' else COL.get(act, '#333333')
        hip = pos + env.hip @ R.T; ft = pos + feet @ R.T; spine = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
        ax.plot(spine[:, 0], spine[:, 1], color=col, lw=9, solid_capstyle='round'); ax.scatter(*spine[0], s=30, color='#eeeeee', zorder=6)
        for i in range(env.n):
            lc = cm((phi[i] % (2 * np.pi)) / (2 * np.pi)); ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=lc, lw=2)
            ax.scatter(*ft[i], s=30, facecolor=lc if grip[i] > .5 else 'white', edgecolor=lc, linewidth=1.5, zorder=4)
        ax.text(0.02, 0.97, f"{k * every * crawl.DT:4.1f} s   driving: {act.upper() if mode == 'switch' else 'BLEND'}   hunger {hunger:.1f}  cold {cold:.1f}", transform=ax.transAxes, va='top', fontsize=11, color=col, weight='bold')
        ax.text(0.02, 0.03, 'green = food   yellow = scent trail, cache at the ends   ♪ = mate   orange = warmth   red = predator', transform=ax.transAxes, fontsize=7.5)

    out = f"{HERE}/results/creature_b{bseed}_legs{legset}_s{seed}_{mode}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=12), dpi=60); plt.close(fig)
    print(f"{out}: points {r['points']:.1f}, food {r['food']}, cache {r['cache']}, mate {r['mate']}, cold {r['cold_s']:.1f} s, caught {r['caught']}, alive {r['alive_s']:.0f} s"); return out


if __name__ == '__main__':
    a = sys.argv; g = lambda i, d, f=int: f(a[i]) if len(a) > i else d
    animate(g(1, 1), g(2, 1), g(3, 300_000), g(4, 30, float), g(5, 'switch', str))
