"""Animate a target-seeking crawler from above:  python crawl_target_anim.py runs/target_<...>.npz [legs] [seed] [steps] [dead leg or -1] [chase|behind|circle]
-> results/<name>_chase_L<legs>.gif. Fixed camera over an arena. The red star is the target; when the crawler's centre comes
within 1.5 m, a new target appears somewhere else in the arena. The rule only ever senses the bearing of the target
(trained with targets 40 m away), so chasing near targets is a test it was not trained on.
Feet: filled = gripping, hollow = lifted. Leg colour = phase of that leg's oscillator (leg rules only)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_target as ct
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
ARENA, REACH = 12.0, 1.5


def chase(kind, theta, L, seed=300_000, steps=900, dead=-1, mode='chase', bearing=0.0, speed=5.0, radius=10.0):
    """Returns the trace and the number of targets reached. mode: chase (targets jump when reached) | behind (one fixed target 10 m
    behind the start) | circle (the target moves on a circle of `radius` m round the start point at `speed` m/s, starting at `bearing`)."""
    env = crawl.Crawler(L); rng = np.random.default_rng(seed)
    if dead >= 0: env.alive[dead] = False
    leg, body = env.reset(seed); ctrl = ct.make(kind, L); ctrl.reset(theta, np.random.default_rng(seed + 1), env)
    new = lambda: rng.uniform(-ARENA + 2, ARENA - 2, 2)
    T = new(); tr, hits, was = [], 0, False
    if mode == 'behind': T = np.array([-10.0, 0.0])
    for t in range(steps):
        if mode == 'circle': a_ = bearing + speed / radius * t * crawl.DT; T = radius * np.array([np.cos(a_), np.sin(a_)])
        d = T - env.pos
        if mode != 'chase':
            ins = np.hypot(*d) < REACH; hits += int(ins and not was); was = ins
        if mode == 'chase' and np.hypot(*d) < REACH:
            hits += 1; T2 = new()
            while np.hypot(*(T2 - env.pos)) < 8: T2 = new()
            T = T2; d = T - env.pos
        cmd = float(np.clip(ct.wrap(np.arctan2(d[1], d[0]) - env.th) / (np.pi / 2), -1, 1))
        leg, body, info = env.step(ctrl.act(leg, body, cmd))
        tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), getattr(ctrl, 'phi', np.zeros(env.n)).copy(), T.copy(), hits, float(np.hypot(*(T - env.pos)))))
    return tr, hits, env


def animate(path, legs=None, seed=300_000, steps=900, dead=-1, every=3, mode='chase'):
    z = np.load(path, allow_pickle=True); kind = str(z['kind']); L = int(legs or z['legs'])
    tr, hits, env = chase(kind, z['theta'], L, seed, steps, dead, mode); tr = tr[::every]
    fig, ax = plt.subplots(figsize=(6, 6)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv')
    gx, gy = np.meshgrid(np.arange(-40, 41, 2), np.arange(-40, 41, 2)); P = np.array([t[0] for t in tr])

    def draw(k):
        pos, th, feet, grip, phi, T, h, _ = tr[k]; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
        cx, cy = (pos if np.abs(pos).max() > ARENA + 2 else np.zeros(2))                       # follow only if it leaves the arena
        ax.clear(); ax.set_xlim(cx - ARENA - 3, cx + ARENA + 3); ax.set_ylim(cy - ARENA - 3, cy + ARENA + 3); ax.set_aspect('equal'); ax.axis('off')
        ax.scatter(gx, gy, s=3, color='#cccccc'); ax.plot(P[:k + 1, 0], P[:k + 1, 1], color='#dddddd', lw=1.5)
        ax.scatter(*T, s=260, marker='*', color='#d62728', zorder=6)
        hip = pos + env.hip @ R.T; ft = pos + feet @ R.T; spine = pos + np.array([[env.hip[:, 0].max() + .3, 0], [env.hip[:, 0].min() - .3, 0]]) @ R.T
        ax.plot(spine[:, 0], spine[:, 1], color='#333333', lw=7, solid_capstyle='round'); ax.scatter(*spine[0], s=22, color='#eeeeee', zorder=5)
        for i in range(env.n):
            if not env.alive[i]: continue
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi)) if kind.startswith('leg') else '#1f77b4'
            ax.plot([hip[i, 0], ft[i, 0]], [hip[i, 1], ft[i, 1]], color=col, lw=1.8)
            ax.scatter(*ft[i], s=22, facecolor=col if grip[i] > .5 else 'white', edgecolor=col, linewidth=1.2, zorder=4)
        ax.text(0.02, 0.97, f'{kind}, {L} legs' + (f', leg {dead} removed' if dead >= 0 else '') + f'   {k * every * crawl.DT:4.1f} s   targets reached: {h}', transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_{mode}_L{L}{'' if dead < 0 else f'_dead{dead}'}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=17), dpi=70); plt.close(fig)
    print(f'{out}: {hits} targets reached in {steps * crawl.DT:.0f} s'); return out


if __name__ == '__main__':
    a = sys.argv; animate(a[1], int(a[2]) if len(a) > 2 else None, int(a[3]) if len(a) > 3 else 300_000, int(a[4]) if len(a) > 4 else 900, int(a[5]) if len(a) > 5 else -1, mode=a[6] if len(a) > 6 else 'chase')
