"""Figures for the project page (docs/, LOG 2026-12-04). python site_figs.py -> docs/media/*.png"""
import os, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Wedge
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'docs', 'media')
INK, INK2 = '#2b1d12', '#6b5a49'

# memory rings: 6 neighbouring units silenced at each of 24 starts; colour = how much the lobe is hurt
d = json.load(open(f'{HERE}/results/mem_lesion_by_position.json')); cm = plt.get_cmap('Oranges')
fig, axs = plt.subplots(3, 3, figsize=(8, 8.6)); fig.subplots_adjust(0.02, 0.06, 0.98, 0.87, 0.05, 0.25)
names = {'hold': 'Hold', 'latest': 'Latest wins', 'bandit': 'Which side is good today'}
for i, sch in enumerate(('hold', 'latest', 'bandit')):
    for j, s in enumerate((1, 2, 3)):
        ax = axs[i, j]; acc = np.array(d[f'{sch}_ring_{s}']); hurt = np.clip((1 - acc) / 0.5, 0, 1)
        for k in range(24):
            a0 = 90 - (k + 1) * 15; ax.add_patch(Wedge((0, 0), 1, a0 + 1, a0 + 14, width=0.38, color=cm(0.08 + 0.9 * hurt[k])))
        ax.text(0, 0, f'{int((acc > 0.95).sum())} of 24\nharmless', ha='center', va='center', fontsize=8.5, color=INK2)
        ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f'{names[sch]}, seed {s}', fontsize=9, color=INK)
fig.suptitle('Where the memory sits in the ring lobes\nEach wedge: 6 neighbouring units silenced, starting there.\nPale = still 100% right; dark = memory gone (a coin toss).', fontsize=10, color=INK)
fig.text(0.5, 0.015, '400 test episodes per wedge; 3 schools x 3 seeds', ha='center', fontsize=8, color=INK2)
fig.savefig(f'{OUT}/memory_rings.png', dpi=110, facecolor='#fbf8f1'); plt.close(fig)

# crops of the 2026-12-04 summary figure (one panel each)
im = Image.open(f'{HERE}/results/fig_20261204.png'); W, H = im.size
boxes = dict(link=(0.0, 0.06, 0.48, 0.5), hub=(0.48, 0.06, 1.0, 0.5), hub_lesion=(0.0, 0.53, 0.52, 1.0), way_home=(0.52, 0.53, 1.0, 1.0))
for k, (a, b, c, e) in boxes.items(): im.crop((int(a * W), int(b * H), int(c * W), int(e * H))).save(f'{OUT}/{k}.png')
print('ok', os.listdir(OUT))
