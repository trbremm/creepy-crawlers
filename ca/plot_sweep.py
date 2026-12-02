"""Plot the fine offset sweep (results/sweep_rep*.json) and test whether bumps repeat across replicates.
Repeatability: detrend each replicate's curve (subtract a quadratic fit in offset), then correlate the residuals between
replicates (Pearson, all 3 pairs of replicates). Near 0 = the bumps are noise; consistently positive = repeatable structure.
Run from this folder:  python plot_sweep.py  -> results/fig_sweep.png, results/sweep_summary.json"""
import json, glob, re, itertools
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

files = sorted(f for f in glob.glob('results/sweep_rep*.json') if re.fullmatch(r'results[\\/]sweep_rep\d+\.json', f))
R = [json.load(open(f)) for f in files]; n = len(R); offs = np.arange(17)
PAIRS = [('still', 'osc'), ('still', 'ship'), ('osc', 'ship')]
BLUE, ORANGE, GREY, INK, INK2 = '#257de0', '#f47230', '#9c9c9c', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': GREY, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2})
fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.8), sharey=True); summ = {}


def resid(y):
    return y - np.polyval(np.polyfit(offs, y, 2), offs)


for ax, (a, b) in zip(axs, PAIRS):
    for kind, col, lab in [('raw', ORANGE, 'raw (just assembled)'), ('readout', BLUE, 'read-out-only healed')]:
        Y = np.array([[r['sweep'][f'{a}+{b}@{k}'][kind]['mixed'] for k in offs] for r in R])
        ax.fill_between(offs, Y.min(0), Y.max(0), color=col, alpha=0.15, lw=0)
        ax.plot(offs, np.median(Y, 0), color=col, lw=2, marker='o', ms=3.5, label=f'{lab}, median')
        cors = [float(np.corrcoef(resid(Y[i]), resid(Y[j]))[0, 1]) for i, j in itertools.combinations(range(n), 2)]
        summ[f'{a}+{b}:{kind}'] = dict(median=np.median(Y, 0).round(2).tolist(), min=Y.min(0).round(2).tolist(), max=Y.max(0).round(2).tolist(),
                                     residual_corr_between_reps=[round(c, 2) for c in cors])
        avg = [r['averaged0'][f'{a}+{b}'][kind]['mixed'] for r in R]
        ax.scatter([0] * n, avg, marker='D', s=22, facecolor='white', edgecolor=col, zorder=5, lw=1.3,
                   label=f'{"raw" if kind == "raw" else "healed"}, offset 0 with weights averaged' if a == 'osc' else None)
        summ[f'{a}+{b}:{kind}']['averaged0'] = [round(x, 2) for x in avg]
    c_raw = np.mean(summ[f'{a}+{b}:raw']['residual_corr_between_reps']); c_ro = np.mean(summ[f'{a}+{b}:readout']['residual_corr_between_reps'])
    ax.set_title(f'{a} + {b}\nbump repeatability r = {c_raw:.2f} raw, {c_ro:.2f} healed', color=INK, fontsize=9.5)
    ax.set_xticks(offs[::2]); ax.grid(axis='y', color='#e6e6e6', lw=0.6); ax.spines[['top', 'right']].set_visible(False)
axs[0].set_ylabel('% wrong on active cells, mixed scenes'); axs[2].legend(frameon=False, fontsize=7.5, loc='upper right')
fig.supxlabel('offset of the second volume in layers (0 = superposed, 16 = side by side); band = range over replicates', color=INK2, fontsize=9)
fig.suptitle(f'Fine offset sweep, {n} replicates', color=INK, fontsize=10)
fig.tight_layout(); fig.savefig('results/fig_sweep.png', dpi=150)
json.dump(summ, open('results/sweep_summary.json', 'w'))
for k, v in summ.items(): print(f"{k:22s} residual corr between replicates {v['residual_corr_between_reps']}  averaged@0 {v['averaged0']}  added@0 median {v['median'][0]}")
