"""Animate a trained legless body from above:  python chain_anim.py runs/<name>.npz [body] [links] [seed] [steps]
-> results/<name>_<body>_N<links>.gif. The camera follows the body; grey dots are fixed on the ground.
Each link is drawn with its width showing how fat it is (contracted = fat = gripping); colour = phase of its oscillator (seg rule only)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chain
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def animate(path, body=None, n=None, seed=300_000, steps=400, every=2):
    z = np.load(path, allow_pickle=True); kind = str(z['kind']); n = int(n or z['n']); body = body or str(z['body'])
    body = 'snake' if body == 'mix' else body
    r = chain.rollout(chain.make(kind, n), z['theta'], seed, n, body, steps, record=True); tr = r['trace'][::every]
    half = 0.6 * n * chain.L0 + 0.5; fig, ax = plt.subplots(figsize=(5, 5)); fig.subplots_adjust(0, 0, 1, 1); cm = plt.get_cmap('hsv')
    gx, gy = np.meshgrid(np.arange(-40, 41), np.arange(-40, 41)); cs = np.array([t[0].mean(0) for t in tr])

    def draw(k):
        W, b, s, phi = tr[k]; c = cs[k]; ax.clear(); ax.set_xlim(c[0] - half, c[0] + half); ax.set_ylim(c[1] - half, c[1] + half); ax.set_aspect('equal'); ax.axis('off')
        ax.scatter(gx, gy, s=4, color='#bbbbbb'); ax.plot(cs[:k + 1, 0], cs[:k + 1, 1], color='#dddddd', lw=2)
        for i in range(n):
            col = cm((phi[i] % (2 * np.pi)) / (2 * np.pi)) if kind == 'seg' else '#1f77b4'
            ax.plot(W[i:i + 2, 0], W[i:i + 2, 1], color=col, lw=9 / (1 + s[i]) * (60 / (2 * half * 10)) * 5, solid_capstyle='round')
        ax.scatter(*W[0], s=40, color='#222222', zorder=5)
        ax.text(0.02, 0.97, f'{kind}, {body}, {n} links   {k * every * chain.DT:4.1f} s', transform=ax.transAxes, va='top', fontsize=10)

    out = f"{HERE}/results/{os.path.basename(path)[:-4]}_{body}_N{n}.gif"
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=25), dpi=70); plt.close(fig)
    print(f"{out}: forward {r['x']:.2f} body lengths, sideways {r['y']:.2f}"); return out


if __name__ == '__main__':
    a = sys.argv; animate(a[1], a[2] if len(a) > 2 else None, int(a[3]) if len(a) > 3 else None, int(a[4]) if len(a) > 4 else 300_000, int(a[5]) if len(a) > 5 else 400)
