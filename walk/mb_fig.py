"""Figure for the mushroom-body live stream (LOG 2026-12-05): learned forgetting rate vs live recovery and live accuracy.
  python mb_fig.py   (needs results/mb_live.json and runs/mb_*.pt)  -> results/mb_live_tradeoff.png"""
import json, glob, os, torch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

live = json.load(open('results/mb_live.json')); col = {'rule': '#2a6f97', 'pair': '#c0703a', 'hour': '#5a8a3a'}
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8), sharex=True)
for f in sorted(glob.glob('runs/mb_*_[0-9].pt')):
    n = os.path.basename(f)[:-3]
    if 'gru' in n: continue
    st = torch.load(f, map_location='cpu')['state']; fr = torch.sigmoid(st['decay']).item(); shape = n.split('_')[1]; L = live[n]; mk = 'o' if '_rev' in n else 's'
    for ax, key in zip(axs, ('recovery_1', 'right_last_200')):
        ax.scatter(fr, L[key], color=col[shape], marker=mk, s=40, edgecolor='white', linewidth=1.5, zorder=3)
for ax, key, t in zip(axs, ('recovery_1', 'right_last_200'), ['right on the 1st encounter after re-tasting a flipped odour', 'right overall, last 200 encounters of the stream']):
    ax.set_xscale('log'); ax.set_xlabel('learned forgetting per encounter'); ax.set_title(t, fontsize=9); ax.grid(alpha=0.25); ax.set_ylim(0.45, 1.0)
    ax.axhline(0.5, color='0.6', lw=0.8, ls=':'); ax.spines[['top', 'right']].set_visible(False)
    ax.axhline(live['hand'][key], color='0.4', lw=0.8); ax.text(0.03, live['hand'][key] + 0.012, 'hand rule (no forgetting)', fontsize=7, color='0.3')
h = [Line2D([], [], color=c, marker='o', ls='', label=k) for k, c in [('one output', col['rule']), ('two hemispheres', col['pair']), ('hourglass', col['hour'])]]
h += [Line2D([], [], color='0.4', marker='s', ls='', label='no reversal practice'), Line2D([], [], color='0.4', marker='o', ls='', label='reversals practised')]
axs[1].legend(handles=h, fontsize=7, loc='lower left', frameon=False)
fig.suptitle('Live stream (500 x 600 encounters, nothing resets): the forgetting rate sets the trade-off; shape matters little (3 seeds each)', fontsize=9)
fig.tight_layout(); fig.savefig('results/mb_live_tradeoff.png', dpi=140); print('ok')
