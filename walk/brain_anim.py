"""Animate the dot-trained brain driving the legged crawler among obstacles:
  python brain_anim.py runs/brain_1.npz [leg set 1|2|3] [seed] [bearing deg] [steps] [n legs] [brain 1 | 0 = plain bearing rule]
-> results/<brain>_on_legs<set>_L<n>_s<seed>[_rule].gif. Camera follows the body. Grey discs = obstacles, red star = target direction.
The three antennae are drawn as lines from the body centre: thin grey when they feel nothing, orange and thicker the nearer an obstacle is.
Leg colour = oscillator phase; body red = touching an obstacle."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, brain as B
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, legset=1, seed=300_000, bearing=0.0, steps=400, n_legs=6, use_brain=True, every=3, half=11.0):
    z = np.load(path); br = B.Brain(int(z['H'])); legs = np.load(f'{HERE}/runs/target_legg_6_{legset}.npz')['theta']
    r = B.run(br, z['theta'] if use_brain else None, seed, np.deg2rad(bearing), body='legs', legs=legs, n_legs=n_legs, steps=steps, record=True)
    tr, env, T, obs = r['trace'][::every], r['env'], r['target'], r['obs']
    fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv'); P = np.array([t[0] for t in tr])
    gx, gy = np.meshgrid(np.arange(-60, 61, 2), np.arange(-60, 61, 2))

    def draw(k):
        pos, th, u, hit, feet, grip, phi = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        ax.clear(); ax.set_xlim(pos[0] - half, pos[0] + half); ax.set_ylim(pos[1] - half, pos[1] + half); ax.set_aspect('equal'); ax.axis('off')
        ax.scatter(gx, gy, s=3, color='#cccccc'); ax.plot(P[:k + 1, 0], P[:k + 1, 1], color='#bbbbbb', lw=1.5)
        for x, y, rad in obs: ax.add_patch(plt.Circle((x, y), rad, color='#888888'))
        d = T - pos; dist = np.hypot(*d); star = T if dist < half - 1 else pos + d / dist * (half - 1); ax.scatter(*star, s=260, marker='*', color='#d62728', zorder=6)
        if use_brain:
            a = B.senses(pos, th, T, obs)[2:]
            for ang, v in zip(th + B.ANT, a):
                e = pos + B.ANTL * (1 - v if v > 0 else 1) * np.array([np.cos(ang), np.sin(ang)])
                ax.plot([pos[0], e[0]], [pos[1], e[1]], color='#ff7f0e' if v > 0 else '#aaaaaa', lw=1 + 3 * v, zorder=3)
        hip = pos + env.hip @ R.T; ft = pos + feet @ R.T; spine = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
        ax.plot(spine[:, 0], spine[:, 1], color='#d62728' if hit else '#333333', lw=9, solid_capstyle='round'); ax.scatter(*spine[0], s=30, color='#eeeeee', zorder=5)
        for i in range(env.n):
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi))
            ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=col, lw=2)
            ax.scatter(*ft[i], s=40, facecolor=col if grip[i] > .5 else 'white', edgecolor=col, linewidth=1.5, zorder=4)
        ax.text(0.02, 0.97, f"{n_legs} legs, {'brain trained on a dot' if use_brain else 'plain bearing rule (no brain)'}   {k * every * crawl.DT:4.1f} s   turn command {u:+.2f}", transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_on_legs{legset}_L{n_legs}_s{seed}{'' if use_brain else '_rule'}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=17), dpi=70); plt.close(fig)
    print(f"{out}: gain {r['gain']:.1f} m, touching {r['touch']:.0%}"); return out


if __name__ == '__main__':
    a = sys.argv; g = lambda i, d, f=int: f(a[i]) if len(a) > i else d
    animate(a[1], g(2, 1), g(3, 300_000), g(4, 0.0, float), g(5, 400), g(6, 6), g(7, 1) != 0)
