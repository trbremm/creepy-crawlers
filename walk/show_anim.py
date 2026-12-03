"""Short animations of the newer parts (LOG 2026-12-03).
  VLAG=1 python show_anim.py thump [brain seed] [leg set] [world seed] [steps]     feet-listening brain walking to a thumper (rings drawn)
  python show_anim.py face [lobe seed] [world seed]                                navigation lobe on legs that spin: goal behind, then walk
  KIND=legr3 python show_anim.py spin [run]                                        the legs alone: spin left, spin right, walk, reverse
Outputs results/show_<what>_....gif."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def body(ax, env, pos, th, feet, grip, cols, bodycol='#333333'):
    c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]]); hip = pos + env.hip @ R.T; ft = pos + feet @ R.T
    sp = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
    ax.plot(sp[:, 0], sp[:, 1], color=bodycol, lw=9, solid_capstyle='round'); ax.scatter(*sp[0], s=30, color='#eeeeee', zorder=6)
    for i in range(env.n):
        ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=cols[i], lw=2.5); ax.scatter(*ft[i], s=45, facecolor=cols[i] if grip[i] > .5 else 'white', edgecolor=cols[i], linewidth=1.5, zorder=5)


def frame(ax, cx, cy, half):
    ax.clear(); ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect('equal'); ax.axis('off')
    gx, gy = np.meshgrid(np.arange(-80, 81, 2), np.arange(-80, 81, 2)); ax.scatter(gx, gy, s=3, color='#cccccc')


def thump(bseed=1, legset=1, seed=4, steps=600, every=3, half=14.0):
    import vib as V
    z = np.load(f'{HERE}/runs/vib_{bseed}_lag.npz'); b = V.Brain(int(z['H'])); legs = np.load(f'{HERE}/runs/target_legg_6_{legset}.npz')['theta']
    r = V.run(b, z['theta'], seed, body='legs', legs=legs, steps=steps, record=True); tr, env, S, ph = r['trace'][::every], r['env'], r['source'], r['phase']
    fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); P = np.array([t[0] for t in tr]); cm = plt.get_cmap('coolwarm')

    def draw(k):
        pos, th, u, x, feet, grip, phi = tr[k]; t = k * every * crawl.DT; frame(ax, pos[0], pos[1], half); ax.plot(P[:k + 1, 0], P[:k + 1, 1], color='#bbbbbb', lw=1.5)
        for j in range(int((t - ph) / V.PERIOD) + 1):
            rad = V.WAVE * (t - ph - j * V.PERIOD)
            if 0 < rad < 60: ax.add_patch(plt.Circle(S, rad, fill=False, color='#9467bd', lw=1.5, alpha=max(0.15, 1 - rad / 45)))
        ax.scatter(*S, s=300, marker='*', color='#9467bd', zorder=4); body(ax, env, pos, th, feet, grip, [cm(float(v)) for v in x[:6]])
        d = S - pos; ax.text(0.02, 0.97, f"{t:4.1f} s   thumper {np.hypot(*d):4.1f} m away   turn command {u:+.2f}\nrings = thumps spreading at 15 m/s.  Foot colour = when that foot felt the last thump:\nblue = first, red = last, grey = it was in the air", transform=ax.transAxes, va='top', fontsize=9)
    out = f'{HERE}/results/show_thump_b{bseed}_legs{legset}_s{seed}.gif'; FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=14), dpi=62); plt.close(fig); print(out, 'gain %.1f m' % r['gain'])


def face(lseed=2, seed=3, steps=260, every=2):
    import pivot as P
    th = np.load(f'{HERE}/runs/pivot_{lseed}_frozen_on_spin.npz')['theta']; r = P.run(th, seed, 'free', bearing=np.pi * 0.999, steps=steps, record=True); tr, env = r['trace'][::every], r['env']
    fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); Pp = np.array([t[0] for t in tr])

    def draw(k):
        pos, thh, feet, grip, phi, dr, _ = tr[k]; frame(ax, -10, 0, 14); ax.plot(Pp[:k + 1, 0], Pp[:k + 1, 1], color='#bbbbbb', lw=1.5)
        ax.annotate('', xy=(-23.5, 0), xytext=(-21, 0), arrowprops=dict(color='#d62728', lw=3)); ax.text(-23.5, 0.7, 'goal', color='#d62728')
        cols = ['#d62728' if d < -0.2 else ('#1f77b4' if d > 0.2 else '#999999') for d in (dr[0] if env.side[i] > 0 else dr[1] for i in range(env.n))]; body(ax, env, pos, thh, feet, grip, cols)
        ax.text(0.02, 0.97, f'{k * every * crawl.DT:3.1f} s   left drive {dr[0]:+.2f}   right drive {dr[1]:+.2f}\nblue legs = walking forward, red legs = reversing', transform=ax.transAxes, va='top', fontsize=10)
    out = f'{HERE}/results/show_face_and_go_{lseed}_s{seed}.gif'; FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=17), dpi=62); plt.close(fig); print(out, 'faced in', r['face'], 's, gain %.1f m' % r['gain'])


def spin(run=1, every=2):
    import crawl_reverse as R
    th = np.load(f'{HERE}/runs/rev_legr3_6_{run}_ft_spin.npz')['theta']; env = crawl.Crawler(6); leg, bd = env.reset(0); ctrl = R.LegRev3(); ctrl.reset(th, np.random.default_rng(1), env)
    plan = [((-1.0, 1.0), 'spin left: left legs reverse, right legs walk'), ((1.0, -1.0), 'spin right'), ((1.0, 1.0), 'walk'), ((-1.0, -1.0), 'reverse')]; tr = []
    for dr, label in plan:
        for t in range(110): leg, bd, info = env.step(ctrl.act(leg, bd, 0.0, dr)); tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), dr, label))
    tr = tr[::every]; fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); Pp = np.array([t[0] for t in tr])

    def draw(k):
        pos, thh, feet, grip, dr, label = tr[k]; frame(ax, 2, 0, 9); ax.plot(Pp[:k + 1, 0], Pp[:k + 1, 1], color='#bbbbbb', lw=1.5)
        cols = ['#d62728' if d < 0 else '#1f77b4' for d in (dr[0] if env.side[i] > 0 else dr[1] for i in range(env.n))]; body(ax, env, pos, thh, feet, grip, cols)
        ax.text(0.02, 0.97, f'{k * every * crawl.DT:3.1f} s   {label}\nblue legs = forward, red legs = reversing', transform=ax.transAxes, va='top', fontsize=10)
    out = f'{HERE}/results/show_legs_spin_{run}.gif'; FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=17), dpi=62); plt.close(fig); print(out)


if __name__ == '__main__':
    a = sys.argv; g = lambda i, d: int(a[i]) if len(a) > i else d
    if a[1] == 'thump': thump(g(2, 1), g(3, 1), g(4, 4), g(5, 600))
    elif a[1] == 'face': face(g(2, 2), g(3, 3))
    else: spin(g(2, 1))
