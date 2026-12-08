"""Paths of the bug in one food arena world (LOG 2026-12-08): python plot.py -> results/bug_paths{SUF}.png, .json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bug as Bg
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

W = int(os.environ.get('WORLD', '100003')); BUG = os.environ.get('BUG', '3333')
mix = dict(zip(('wave', 'cord', 'leg', 'seek'), map(int, BUG))); hand = ('seek', 'cord', 'clock', 'wave', 'leg')
runs = [(f'parts {BUG}, 4 segments', 4, dict(mix=mix)), (f'parts {BUG}, 6 segments (not trained)', 6, dict(mix=mix)),
        (f'parts {BUG}, 8 segments (not trained)', 8, dict(mix=mix)), ('hand rules, 4 segments', 4, dict(seed=1, hand=hand)),
        ('straight walker, 4 segments', 4, dict(seed=1, hand=hand, steer=lambda t: 0.0))]
fig, axs = plt.subplots(1, len(runs), figsize=(4 * len(runs), 4.4)); out = {}
for ax, (name, ns, kw) in zip(axs, runs):
    b = Bg.make(kw.get('seed'), ns, hand=kw.get('hand', ()), steer=kw.get('steer'), mix=kw.get('mix')); r = Bg.day(b, ns, W, track=True)
    p = np.array(r['path']); out[name] = dict(eaten=r['eaten'], dist=r['dist'], path=r['path'])
    ax.add_patch(plt.Circle((0, 0), Bg.R_ARENA, fill=False, ls=':', color='grey'))
    ax.plot(p[:, 0], p[:, 1], lw=1); ax.plot(p[0, 0], p[0, 1], 'go'); ax.set_aspect('equal'); ax.set_xlim(-35, 35); ax.set_ylim(-35, 35)
    ax.set_title(f'{name}\nfood eaten {r["eaten"]} in {Bg.SECS:.0f} s', fontsize=9)
plt.tight_layout(); plt.savefig(f'{HERE}/results/bug_paths{os.environ.get("SUF", "")}.png', dpi=110); json.dump(out, open(f'{HERE}/results/bug_paths{os.environ.get("SUF", "")}.json', 'w'))
print({k: (v['eaten'], round(v['dist'], 1)) for k, v in out.items()})
