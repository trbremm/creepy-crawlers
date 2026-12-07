"""Figure for the modular-addition result (18 runs) -> results/modadd.png (also copied to docs/media/)."""
import os, json, glob, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); NS = [8, 16, 32, 64, 128]
COL = dict(cyl_loop='#257de0', torus='#f47230', cyl_open='#00b894')
LAB = dict(cyl_loop='looping cylinder', torus='bent torus', cyl_open='open cylinder')
fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
for ax, a, title in zip(axs, (1, 0), ('Distance + axis', 'Distance only')):
    for g in ('cyl_loop', 'torus', 'cyl_open'):
        rows = np.array([[json.load(open(f))['test'][str(n)]['S']['exact'] * 100 for n in NS] for f in sorted(glob.glob(f'{HERE}/results/modadd_{g}_D1_A{a}_s?.json'))])
        for r in rows: ax.plot(NS, r, color=COL[g], lw=1, alpha=0.35)
        m = rows.mean(0); ax.plot(NS, m, color=COL[g], lw=2, marker='o', ms=6, mec='white', mew=1.5, label=LAB[g])
        ax.annotate(LAB[g], (NS[-1], m[-1]), xytext=(6, 0), textcoords='offset points', va='center', fontsize=9, color='#333')
    ax.set_xscale('log', base=2); ax.set_xticks(NS); ax.set_xticklabels(NS); ax.set_xlim(7, 300); ax.set_ylim(-3, 103)
    ax.axvspan(7, 9.5, color='#000', alpha=0.05, lw=0); ax.text(8, 50, 'trained', rotation=90, va='center', ha='center', fontsize=8, color='#666')
    ax.set_title(title, fontsize=11, loc='left'); ax.set_xlabel('bits (one per slice)', fontsize=9.5)
    ax.grid(axis='y', color='#e5e5e5', lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#bbb')
    ax.tick_params(colors='#555', labelsize=9)
axs[0].set_ylabel('sums exactly right (%)', fontsize=9.5)
axs[0].legend(frameon=False, fontsize=9, loc='lower left')
fig.suptitle('Addition with the carry wrapping from the top bit to the bottom: thin lines = 3 seeds, thick = mean', fontsize=10, x=0.01, ha='left', color='#333')
plt.tight_layout(); plt.savefig(f'{HERE}/results/modadd.png', dpi=150, facecolor='white'); print('ok')
