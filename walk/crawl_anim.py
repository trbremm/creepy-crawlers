"""Animate a trained crawler from above:  python crawl_anim.py runs/<name>.npz [legs] [dead leg index or -1] [seed] [steps]
-> results/<name>_L<legs>[_dead<j>].gif. The camera follows the body; grey dots are fixed on the ground.
Feet: filled = gripping the ground, hollow = lifted. Leg colour = the phase of that leg's oscillator (leg rule only)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_es
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, legs=None, dead=-1, seed=300_000, steps=300, every=2):
    z = np.load(path, allow_pickle=True); kind = str(z['kind']); L = int(legs or z['legs'])
    r = crawl_es.rollout(crawl_es.make(kind, L), z['theta'], seed, L, steps, dead=(dead,) if dead >= 0 else (), record=True)
    tr, env = r['trace'][::every], r['env']; half = max(3.0, 0.4 * L + 1.5)
    fig, ax = plt.subplots(figsize=(5, 5)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv')
    gx, gy = np.meshgrid(np.arange(-5, 80), np.arange(-30, 31))

    def draw(k):
        pos, th, feet, grip, phi = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        ax.clear(); ax.set_xlim(pos[0] - half, pos[0] + half); ax.set_ylim(pos[1] - half, pos[1] + half); ax.set_aspect('equal'); ax.axis('off')
        ax.scatter(gx, gy, s=4, color='#bbbbbb'); path_ = np.array([t[0] for t in tr[:k + 1]]); ax.plot(path_[:, 0], path_[:, 1], color='#dddddd', lw=2)
        hip = pos + env.hip @ R.T; ft = pos + feet @ R.T; spine = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
        ax.plot(spine[:, 0], spine[:, 1], color='#333333', lw=14, solid_capstyle='round')
        head = spine[0]; ax.scatter(*head, s=60, color='#eeeeee', zorder=5)
        for i in range(env.n):
            if not env.alive[i]: continue
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi)) if kind.startswith('leg') else '#1f77b4'
            ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=col, lw=3)
            ax.scatter(*ft[i], s=70, facecolor=col if grip[i] > .5 else 'white', edgecolor=col, linewidth=2, zorder=4)
        ax.text(0.02, 0.97, f'{kind}, {L} legs' + (f', leg {dead} removed' if dead >= 0 else '') + f'   {k * every * crawl.DT:4.1f} s   {pos[0]:5.1f} m',
                transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_L{L}{'' if dead < 0 else f'_dead{dead}'}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=25), dpi=70); plt.close(fig)
    print(f"{out}: forward {r['x']:.1f} m, sideways {r['y']:.1f}, belly down {r['belly']:.0%}"); return out


if __name__ == '__main__':
    a = sys.argv; animate(a[1], int(a[2]) if len(a) > 2 else None, int(a[3]) if len(a) > 3 else -1, int(a[4]) if len(a) > 4 else 300_000, int(a[5]) if len(a) > 5 else 300)
