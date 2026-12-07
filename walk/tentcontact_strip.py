"""Film strip of one episode per row: python strip.py <out.png> <n> <object index> <who> [<who> ...]"""
import os, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
import tentcontact as C, tentacle as tt
out, n, oi, whos = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
p = C.sample_objects(100, 31_000)[oi]
if os.environ.get('BLOB') == '1': p = dict(p, blob=True)
times = [0.4, 1.0, 1.6, 2.4, 3.9] if C.T_END <= 4 else [0.5, 1.5, 2.5, 4.0, C.T_END - 0.1]; names = dict(limp='limp arm', reflex='hand-written curl (reference)', stiff='stiff arm')
fig, ax = plt.subplots(len(whos), len(times), figsize=(2.6 * len(times), 2.75 * len(whos)), squeeze=False)
def shape(a, c, rot, col):
    s = p['size']
    if p['shape'] == 0: a.add_patch(Circle(c, s, fc=col, ec='k', lw=0.8))
    elif p['shape'] == 1:
        co, si = np.cos(rot), np.sin(rot); q = np.array([[-s, -s], [s, -s], [s, s], [-s, s]]); a.add_patch(Polygon(c + np.stack([q[:, 0] * co + q[:, 1] * si, -q[:, 0] * si + q[:, 1] * co], 1), fc=col, ec='k', lw=0.8))
    else:
        u = np.array([s * np.cos(rot), -s * np.sin(rot)]); a.plot([c[0] - u[0], c[0] + u[0]], [c[1] - u[1], c[1] + u[1]], color='k', lw=0.5 * s * 2 * 72 * 2.6 / 2.0 + 1.6, solid_capstyle='round'); a.plot([c[0] - u[0], c[0] + u[0]], [c[1] - u[1], c[1] + u[1]], color=col, lw=0.5 * s * 2 * 72 * 2.6 / 2.0, solid_capstyle='round')
for r, who in enumerate(whos):
    res, tr = C.episode(n, p, C.make(C.load(who), n), trace=True)
    for c, t in enumerate(times):
        P, oc, orot, k, beads = tr[min(len(tr) - 1, int(round(t / (5 * C.DTT))))]; a = ax[r, c]
        rad = tt.radii(n)
        for j in range(n): a.plot(P[j:j + 2, 0], P[j:j + 2, 1], color='#8a3b5c', lw=max(1.5, rad[j] * 2 * 72 * 2.6 / 2.0), solid_capstyle='round')
        col = '#f2b84b' if k > 0 else '#9fd39f'
        if os.environ.get('STEP') == '7': a.plot([p['tgt_r'] * np.sin(p['tgt_a'])], [tt.BASEZ - p['tgt_r'] * np.cos(p['tgt_a'])], marker='x', color='k', ms=9, mew=2)      # the target
        if os.environ.get('HALO_DRAW') == '1': a.add_patch(Circle(oc, (1.0, 1.41, 1.5)[p['shape']] * p['size'] + 0.10, fc='#f6e7b0', ec='#c9a94a', lw=0.6, ls='--', alpha=0.45))      # the touch-through layer, drawn as a circle (roughly)
        if beads:
            for bxy in beads: a.add_patch(Circle(bxy, 0.45 * p['size'], fc=col, ec='k', lw=0.5, alpha=0.85))
        else: shape(a, oc, orot + (p['rot'] if p['shape'] == 1 else 0) if p['shape'] == 1 else p['rot'] + orot, col)
        a.set_xlim(-1.0, 1.0); a.set_ylim(0.5, 2.5); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
        if r == 0: a.set_title(f'{t:.1f} s', fontsize=10)
        if c == 0: a.set_ylabel(os.environ.get('LABEL') or names.get(who, f'learned cell, run {who}') + f"\nin touch {100 * res['touch']:.0f}% of the time", fontsize=8)
fig.suptitle(os.environ.get('TITLE', f'{n} segments; the object turns orange while it is touched'), fontsize=10); fig.tight_layout(); fig.savefig(out, dpi=110); print(out)
