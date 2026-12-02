"""Animate a millipede from above:  python milli_anim.py runs/milli_<kind>_<seed>.npz [segments] [dead leg or -1] [command] [seed] [steps]
-> results/milli_<kind>_<seed>_S<segments>[_dead<j>][_cmd<c>].gif. The camera follows the body; grey dots are fixed on the ground.
Feet: filled = gripping, hollow = lifted. Leg colour = phase of that leg's oscillator, so the travelling wave shows as a
colour gradient along the body. Segments with their belly on the ground are drawn red.
Env SHAPE=<family> or random:<seed>: draw and run that body shape (shapes.py).
Env COURSE=<posts|gaps|mixed|wall> (REACH=metres): run on that obstacle course (world.py); posts grey, gaps hatched.
Env KNOB=k: set the wave-length dial to k segments (same-side phase offsets -+2pi/k, as in milli_knob.py)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, milli, milli_es
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, nseg=None, dead=-1, cmd=0.0, seed=300_000, steps=300, every=2, out=None):
    z = np.load(path, allow_pickle=True); ns = int(nseg or z['nseg']); stiff = bool(z['stiff'])
    theta = z['theta'].copy(); kn = int(os.environ.get('KNOB', '0'))
    if kn: theta[10], theta[11] = -2 * np.pi / kn, 2 * np.pi / kn
    crs = os.environ.get('COURSE', ''); rch = float(os.environ['REACH']) if os.environ.get('REACH') else None; import world
    wld = world.course(crs, np.random.default_rng(seed + 7)) if crs else None
    sh = os.environ.get('SHAPE', ''); import shapes
    body = (shapes.random_shape(np.random.default_rng(int(sh.split(':')[1])), ns) if sh.startswith('random:') else shapes.family(sh, ns)) if sh else None
    r = milli_es.rollout(theta, seed, ns, steps, dead=(dead,) if dead >= 0 else (), cmd=cmd, stiff=stiff, record=True, shape=body, course=crs or None, reach=rch)
    fall_k = (r.get('fall_t', 10 ** 9)) // every
    tr, env = r['trace'][::every], r['env']; half = max(3.5, 0.45 * ns * milli.SEG + 1.5)
    fig, ax = plt.subplots(figsize=(5.5, 5.5)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv')
    gx, gy = np.meshgrid(np.arange(-40, 80), np.arange(-60, 61))

    def draw(k):
        pos, th, feet, grip, phi, cen, psi = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        mid = pos + cen.mean(0) @ R.T
        ax.clear(); ax.set_xlim(mid[0] - half, mid[0] + half); ax.set_ylim(mid[1] - half, mid[1] + half); ax.set_aspect('equal'); ax.axis('off')
        sel = (np.abs(gx - mid[0]) < half + 1) & (np.abs(gy - mid[1]) < half + 1); ax.scatter(gx[sel], gy[sel], s=4, color='#bbbbbb')
        if wld is not None:
            for x0, y0, x1, y1 in wld.gaps: ax.add_patch(plt.Rectangle((x0, max(y0, mid[1] - half - 1)), x1 - x0, 2 * half + 2, color='#8c564b', alpha=0.35, hatch='//'))
            for px, py, pr in wld.posts: ax.add_patch(plt.Circle((px, py), pr, color='#7f7f7f', zorder=2.5))
        path_ = np.array([t[0] + t[5].mean(0) @ np.array([[np.cos(t[1]), -np.sin(t[1])], [np.sin(t[1]), np.cos(t[1])]]).T for t in tr[:k + 1]])
        ax.plot(path_[:, 0], path_[:, 1], color='#dddddd', lw=2)
        cw = pos + cen @ R.T; ft = pos + feet @ R.T
        sup = env.support(grip)
        hip = np.repeat(cw, 2, 0)
        for i in range(env.n):
            if not env.alive[i]: continue
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi))
            ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=col, lw=2.5, zorder=2)
            ax.scatter(*ft[i], s=40, facecolor=col if grip[i] > .5 else 'white', edgecolor=col, linewidth=1.5, zorder=4)
        hd = np.stack([np.cos(th + psi), np.sin(th + psi)], 1)
        for j in range(ns):                                                    # each segment as a bar, thickness = body width
            e0, e1 = cw[j] + hd[j] * env.L[j] / 2 * 0.9, cw[j] - hd[j] * env.L[j] / 2 * 0.9
            ax.plot([e0[0], e1[0]], [e0[1], e1[1]], color='#333333' if sup[j] else '#d62728', lw=4 + 18 * env.W[j], solid_capstyle='round', zorder=3)
        ax.scatter(*cw[0], s=70, color='#eeeeee', zorder=5)
        cen_x = mid[0] - (tr[0][0] + tr[0][5].mean(0))[0]
        ax.text(0.02, 0.97, f"{z['kind']}, {ns} segments" + (f', {sh}' if sh else '') + (f', wave {kn} seg' if kn else '') + (f', leg {dead} removed' if dead >= 0 else '') + (f', command {cmd:+.1f}' if cmd else '') +
                f'   {k * every * crawl.DT:4.1f} s   {cen_x:5.1f} m' + ('   FELL IN' if (r['fallen'] and k >= fall_k) else ''), transform=ax.transAxes, va='top', fontsize=10)

    out = out or f"{HERE}/results/{os.path.basename(path)[:-4]}_S{ns}{'' if dead < 0 else f'_dead{dead}'}{'' if not cmd else f'_cmd{cmd:+.0f}'}{f'_wave{kn}' if kn else ''}{'_' + sh.replace(':', '') if sh else ''}{'_' + crs if crs else ''}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=25), dpi=70); plt.close(fig)
    print(f"{out}: forward {r['x']:.1f} m, sideways {r['y']:.1f}, heading {r['heading']:.2f}, belly down {r['belly']:.0%}"); return out


if __name__ == '__main__':
    a = sys.argv
    animate(a[1], int(a[2]) if len(a) > 2 else None, int(a[3]) if len(a) > 3 else -1, float(a[4]) if len(a) > 4 else 0.0,
            int(a[5]) if len(a) > 5 else 300_000, int(a[6]) if len(a) > 6 else 300)
