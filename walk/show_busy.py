"""The same skill brain in a quiet world and in the same world made busy (LOG 2026-12-04, owner: "Any images to show me?").
  python show_busy.py [skill] [brain file] [world seed] [level]
Left: level 0. Right: level L (default 2): other chirpers, wind clicks, leaves, look-alikes, drafts, gusts.
Outputs results/show_busy_<skill>_s<seed>_L<L>.gif."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import skills as S
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

MATE, OTHER, BODY, LEAF, GLINT, PUFF = '#6a4ce2', '#9c9c9c', '#191919', '#008a17', '#f2a600', '#ec4647'


def record(brain, theta, skill, seed, L):
    snaps, orig = [], S.update

    def upd(w, pos, hit, th=0.0, cdir=0.0):
        end = orig(w, pos, hit, th, cdir); t = w['n'] * S.DT
        snaps.append(dict(pos=pos.copy(), th=th, ear=w['ear'].copy(), gust=w.get('gust', np.zeros(2)).copy(),
                          mate_on=w['S'] is not None and ((t + w['phase']) % 0.6) < 0.15,
                          chirp=[(q.copy(), ((t + ph) % pp) < 0.15) for q, pp, ph in zip(w.get('chirp', []), w.get('chirp_p', []), w.get('chirp_ph', []))],
                          leaf=np.array(w.get('leaf', np.zeros((0, 2)))).copy(), glint=np.array(w.get('glint', np.zeros((0, 2)))).copy(), puff=np.array(w.get('puff', np.zeros((0, 2)))).copy()))
        return end
    S.update = upd
    try: r = S.run(brain, theta, skill, seed, noise=L, record=True)
    finally: S.update = orig
    return r, snaps


def main():
    skill = sys.argv[1] if len(sys.argv) > 1 else 'listen'; f = sys.argv[2] if len(sys.argv) > 2 else 'runs/skill_listen_1_cur.npz'
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 200_003; L = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
    z = np.load(f'{HERE}/{f}'); brain = S.Brain(int(z['H'])); th = z['theta']
    (r0, s0), (r1, s1) = record(brain, th, skill, seed, 0.0), record(brain, th, skill, seed, L)
    goal = r0['world']['S'] if skill == 'listen' else (r0['world']['T'] if r0['world']['T'] is not None else r0['world']['Wm'])
    Q = np.array([q['pos'] for q in s0 + s1] + [goal, np.zeros(2)] + [c for c, _ in s1[0]['chirp']]); lo, hi = Q.min(0), Q.max(0); cx, cy = (lo + hi) / 2; half = max(hi - lo) / 2 + 5
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.6)); fig.subplots_adjust(0.01, 0.01, 0.99, 0.82, wspace=0.03)
    n = min(len(s0), len(s1)); every = 3

    def panel(ax, snaps, k, title, score):
        ax.clear(); ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values(): sp.set_color('#dddddd')
        s = snaps[k]; P = np.array([q['pos'] for q in snaps[:k + 1]])
        if len(s['puff']): ax.scatter(*s['puff'].T, s=900, color=PUFF, alpha=0.08, lw=0)
        if len(s['leaf']): ax.scatter(*s['leaf'].T, s=18, marker='o', color=LEAF, alpha=0.6, lw=0)
        if len(s['glint']): ax.scatter(*s['glint'].T, s=40, marker='D', color=GLINT, alpha=0.7, lw=0)
        for q, on in s['chirp']:
            ax.scatter(*q, s=170, marker='*', color=OTHER, zorder=3)
            if on: ax.add_patch(plt.Circle(q, 2.5, fill=False, color=OTHER, lw=2))
        ax.scatter(*goal, s=320, marker='*', color=MATE, zorder=4)
        if s['mate_on']: ax.add_patch(plt.Circle(goal, 2.5, fill=False, color=MATE, lw=2.5))
        ax.plot(P[:, 0], P[:, 1], color='#999999', lw=1.5); p, h = s['pos'], s['th']
        ax.scatter(*p, s=80, color=BODY, zorder=6); ax.plot([p[0], p[0] + 2.2 * np.cos(h)], [p[1], p[1] + 2.2 * np.sin(h)], color=BODY, lw=2.5, zorder=6)
        for e, side in zip(s['ear'], (1, -1)):   # ears point out to each side (EARS), bar length = loudness
            a = h + side * S.EARS if np.ndim(S.EARS) == 0 else h + S.EARS[0 if side == 1 else 1]
            ax.plot([p[0], p[0] + 6 * e * np.cos(a)], [p[1], p[1] + 6 * e * np.sin(a)], color=MATE, lw=3, alpha=0.8, zorder=5)
        if np.hypot(*s['gust']) > 0: ax.annotate('', xy=(cx - half + 4 + 8 * s['gust'][0], cy + half - 4 + 8 * s['gust'][1]), xytext=(cx - half + 4, cy + half - 4), arrowprops=dict(arrowstyle='->', color='#666666', lw=1.5))
        ax.set_title(f"{title}\n{k * S.DT:3.1f} s   {np.hypot(*(goal - p)):4.1f} m from the mate   (this world, at the end: {score:+.1f} m gained)", fontsize=9, color='#191919')

    def draw(i):
        k = min(i * every, n - 1); panel(axs[0], s0, k, 'Quiet world', r0['score']); panel(axs[1], s1, k, f'Same world, busy (level {L:g})', r1['score'])
    fig.suptitle(f"The '{skill}' brain (152 numbers), trained in a quiet world, tested in both.  Purple star = its mate (ring when it chirps);\n"
                 "grey stars = other chirpers; purple bars = how loud each ear hears; green dots = leaves; yellow = look-alikes; arrow top-left = wind gust", fontsize=9, color='#191919')
    out = f'{HERE}/results/show_busy_{skill}_s{seed}_L{L:g}.gif'; FuncAnimation(fig, draw, frames=n // every + 1).save(out, writer=PillowWriter(fps=15), dpi=80); plt.close(fig)
    print(out, 'quiet %.1f  busy %.1f' % (r0['score'], r1['score']))


if __name__ == '__main__':
    main()
