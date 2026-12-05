"""The hearing brain in the same busy world, with raw ears and with the tape rhythm lobe in front (LOG 2026-12-05 06:20).
  python show_rhythm.py [world seed] [level] -> results/show_rhythm_s<seed>_L<level>.gif"""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import skills as S, rhythm as R, show_busy as B
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 200_012; L = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
z = np.load(f'{HERE}/runs/skill_listen_1_cur.npz'); brain, th = S.Brain(int(z['H'])), z['theta']
r0, s0 = B.record(brain, th, 'listen', seed, L)
S.EAR_FILTER = R.Live(f'{HERE}/runs/rhythm_tape_1.pt'); r1, s1 = B.record(brain, th, 'listen', seed, L); S.EAR_FILTER = None
goal = r0['world']['S']; Q = np.array([q['pos'] for q in s0 + s1] + [goal, np.zeros(2)] + [c for c, _ in s0[0]['chirp']]); lo, hi = Q.min(0), Q.max(0)
cx, cy = (lo + hi) / 2; half = max(hi - lo) / 2 + 5
fig, axs = plt.subplots(1, 2, figsize=(11, 6.6)); fig.subplots_adjust(0.01, 0.01, 0.99, 0.82, wspace=0.03); n = min(len(s0), len(s1))

def panel(ax, snaps, k, title, score):
    ax.clear(); ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    s = snaps[k]; P = np.array([q['pos'] for q in snaps[:k + 1]])
    if len(s['leaf']): ax.scatter(*s['leaf'].T, s=18, color=B.LEAF, alpha=0.6, lw=0)
    for q, on in s['chirp']:
        ax.scatter(*q, s=170, marker='*', color=B.OTHER, zorder=3)
        if on: ax.add_patch(plt.Circle(q, 2.5, fill=False, color=B.OTHER, lw=2))
    ax.scatter(*goal, s=320, marker='*', color=B.MATE, zorder=4)
    if s['mate_on']: ax.add_patch(plt.Circle(goal, 2.5, fill=False, color=B.MATE, lw=2.5))
    ax.plot(P[:, 0], P[:, 1], color='#999999', lw=1.5); p, h = s['pos'], s['th']
    ax.scatter(*p, s=80, color=B.BODY, zorder=6); ax.plot([p[0], p[0] + 2.2 * np.cos(h)], [p[1], p[1] + 2.2 * np.sin(h)], color=B.BODY, lw=2.5, zorder=6)
    for e, side in zip(s['ear'], (0, 1)): a = h + S.EARS[side]; ax.plot([p[0], p[0] + 6 * e * np.cos(a)], [p[1], p[1] + 6 * e * np.sin(a)], color=B.MATE, lw=3, alpha=0.8, zorder=5)
    ax.set_title(f"{title}\n{k * S.DT:3.1f} s   {np.hypot(*(goal - p)):4.1f} m from the mate   (at the end: {score:+.1f} m gained)", fontsize=9)

def draw(i):
    k = min(i * 3, n - 1); panel(axs[0], s0, k, 'Raw ears', r0['score']); panel(axs[1], s1, k, 'With the tape rhythm lobe (178 numbers) in front of each ear', r1['score'])
fig.suptitle(f"The same hearing brain in the same busy world (level {L:g}). Purple star = its mate, chirping every 0.6 s; grey stars = other chirpers with other rhythms.\n"
             "Purple bars = how loud each ear hears. The lobe lets through only sounds that keep the mate's rhythm.", fontsize=9)
out = f'{HERE}/results/show_rhythm_s{seed}_L{L:g}.gif'; FuncAnimation(fig, draw, frames=n // 3 + 1).save(out, writer=PillowWriter(fps=15), dpi=80); plt.close(fig); print(out, round(r0['score'], 1), round(r1['score'], 1))
