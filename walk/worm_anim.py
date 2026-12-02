"""Animate a snake or snail from above:  python worm_anim.py runs/worm_<mode>_<kind>_<seed>.npz [segments] [command] [seed] [steps]
-> results/worm_<mode>_<kind>_<seed>_S<segments>[_cmd<c>].gif. The camera follows the body; grey dots are fixed on the ground.
Each segment is a dot coloured by its oscillator's phase (cell controller), so the travelling wave shows as a colour
gradient. Snail: a segment's size shows its grip (big = holding the ground, small = gliding)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, worm, worm_es
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, nseg=None, cmd=0.0, seed=300_000, steps=300, every=2):
    z = np.load(path, allow_pickle=True); kind, mode = str(z['kind']), str(z['mode']); ns = int(nseg or z['nseg'])
    r = worm_es.rollout(kind, z['theta'], seed, mode, ns, steps, cmd=cmd, record=True)
    tr = r['trace'][::every]; half = max(3.0, 0.35 * ns * worm.SEG + 1.5)
    fig, ax = plt.subplots(figsize=(5.5, 5.5)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv')
    gx, gy = np.meshgrid(np.arange(-60, 80), np.arange(-60, 61))
    rot = lambda th: np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])

    def draw(k):
        pos, th, cen, psi, g, e, phi = tr[k]; cw = pos + cen @ rot(th).T; mid = cw.mean(0)
        ax.clear(); ax.set_xlim(mid[0] - half, mid[0] + half); ax.set_ylim(mid[1] - half, mid[1] + half); ax.set_aspect('equal'); ax.axis('off')
        sel = (np.abs(gx - mid[0]) < half + 1) & (np.abs(gy - mid[1]) < half + 1); ax.scatter(gx[sel], gy[sel], s=4, color='#bbbbbb')
        path_ = np.array([(t[0] + t[2] @ rot(t[1]).T).mean(0) for t in tr[:k + 1]]); ax.plot(path_[:, 0], path_[:, 1], color='#dddddd', lw=2)
        ax.plot(cw[:, 0], cw[:, 1], color='#555555', lw=10 if mode == 'snake' else 14, solid_capstyle='round', zorder=2)
        col = [cm((p % (2 * np.pi)) / (2 * np.pi)) for p in phi] if kind.startswith('cell') else ['#2ca02c'] * ns
        size = 40 + 120 * g if mode == 'snail' else np.full(ns, 50)
        ax.scatter(cw[:, 0], cw[:, 1], s=size, c=col, zorder=3, edgecolor='k', linewidth=0.5)
        ax.scatter(*cw[0], s=90, color='#eeeeee', edgecolor='k', zorder=4)
        x0 = (tr[0][0] + tr[0][2] @ rot(tr[0][1]).T).mean(0)[0]
        ax.text(0.02, 0.97, f'{mode}, {kind}, {ns} segments' + (f', command {cmd:+.1f}' if cmd else '') + f'   {k * every * crawl.DT:4.1f} s   {mid[0] - x0:5.1f} m',
                transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_S{ns}{'' if not cmd else f'_cmd{cmd:+.0f}'}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=25), dpi=70); plt.close(fig)
    print(f"{out}: forward {r['x']:.1f} m, sideways {r['y']:.1f}, heading {r['heading']:.2f}"); return out


if __name__ == '__main__':
    a = sys.argv
    animate(a[1], int(a[2]) if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.0, int(a[4]) if len(a) > 4 else 300_000, int(a[5]) if len(a) > 5 else 300)
