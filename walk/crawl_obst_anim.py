"""Animate a crawler among obstacles:  python crawl_obst_anim.py runs/obst_lego_6_1_ft.npz [legs] [seed] [bearing deg] [steps] [feeler 1|0]
-> results/<name>_obst_L<legs>_s<seed>[_blind].gif. Camera follows the body. Grey discs = obstacles, red star = target direction
(drawn at the edge of view when far). Leg colour = oscillator phase; a foot is drawn large when its feeler senses an obstacle."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_obst as co
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, legs=None, seed=300_000, bearing=0.0, steps=400, feel=True, every=3, half=11.0):
    z = np.load(path, allow_pickle=True); L = int(legs or z['legs']); th0 = z['theta']
    theta = th0 if len(th0) == 33 else np.concatenate([th0[:28], np.zeros(5)])
    r = co.rollout(co.LegObst(), theta, seed, np.deg2rad(bearing), L, steps, feel=feel, record=True); tr, env, T, obs = r['trace'][::every], r['env'], r['target'], r['obs']
    fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv'); P = np.array([t[0] for t in tr])
    gx, gy = np.meshgrid(np.arange(-60, 61, 2), np.arange(-60, 61, 2))

    def draw(k):
        pos, th, feet, grip, phi, o, hit = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        ax.clear(); ax.set_xlim(pos[0] - half, pos[0] + half); ax.set_ylim(pos[1] - half, pos[1] + half); ax.set_aspect('equal'); ax.axis('off')
        ax.scatter(gx, gy, s=3, color='#cccccc'); ax.plot(P[:k + 1, 0], P[:k + 1, 1], color='#bbbbbb', lw=1.5)
        for x, y, rad in obs: ax.add_patch(plt.Circle((x, y), rad, color='#888888'))
        d = T - pos; dist = np.hypot(*d); star = T if dist < half - 1 else pos + d / dist * (half - 1); ax.scatter(*star, s=260, marker='*', color='#d62728', zorder=6)
        hip = pos + env.hip @ R.T; ft = pos + feet @ R.T; spine = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
        ax.plot(spine[:, 0], spine[:, 1], color='#d62728' if hit else '#333333', lw=9, solid_capstyle='round'); ax.scatter(*spine[0], s=30, color='#eeeeee', zorder=5)
        for i in range(env.n):
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi))
            ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=col, lw=2)
            ax.scatter(*ft[i], s=30 + 150 * o[i], facecolor=col if grip[i] > .5 else 'white', edgecolor=col, linewidth=1.5, zorder=4)
        ax.text(0.02, 0.97, f"{L} legs, feeler {'on' if feel else 'OFF'}   {k * every * crawl.DT:4.1f} s   body red = touching", transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_obst_L{L}_s{seed}{'' if feel else '_blind'}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=17), dpi=70); plt.close(fig)
    print(f"{out}: gain {r['gain']:.1f} m, touching {r['touch']:.0%}"); return out


if __name__ == '__main__':
    a = sys.argv; animate(a[1], int(a[2]) if len(a) > 2 else None, int(a[3]) if len(a) > 3 else 300_000, float(a[4]) if len(a) > 4 else 0.0, int(a[5]) if len(a) > 5 else 400, (a[6] != '0') if len(a) > 6 else True)
