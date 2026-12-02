"""Pool results/sparith_rep*.json over replicates: medians and ranges as markdown, plus two figures.
Run from this folder:  python summarize.py   -> results/summary.md, results/fig_overlay.png, results/fig_profiles.png"""
import json, glob, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

files = sorted(f for f in glob.glob('results/sparith_rep*.json') if re.fullmatch(r'results[\\/]sparith_rep\d+\.json', f))
R = [json.load(open(f)) for f in files]; n = len(R)
FAMS = ['still', 'osc', 'ship', 'mixed', 'soup']
BLUE, ORANGE, AQUA, GREY, INK, INK2 = '#257de0', '#f47230', '#00b894', '#9c9c9c', '#191919', '#666666'
L = []
def med(xs): xs = np.array(xs, float); return f'{np.median(xs):.2f} [{xs.min():.2f}–{xs.max():.2f}]' if len(xs) > 1 else f'{xs[0]:.2f}'
def row(name, getter): L.append(f'| {name} | ' + ' | '.join(med([getter(r)[f] for r in R]) for f in FAMS) + ' |')
HDR = '| | ' + ' | '.join(FAMS) + ' |\n|---|' + '---|' * len(FAMS)

L += [f'# Spatial arithmetic: {n} replicates (files: {", ".join(files)})', '',
      'All numbers: % wrong on **active cells** (alive or with a live neighbour), test sets of 256 boards per family.',
      f'Cells show median [min–max] over the {n} replicates.', '', '## Baselines and parents', '', HDR]
row('all dead', lambda r: r['baselines']['all_dead:act']); row('copy input', lambda r: r['baselines']['copy_input:act'])
for f in FAMS: row(f'parent {f}', lambda r, f=f: r['parents'][f]['act'])
L += ['', '## Sanity checks', '']
for i, r in enumerate(R):
    s = r['sanity']; L.append(f"- rep {r['rep']}: own family best {s['own_family_best']}; self side-by-side max change "
                             f"{s['self_side_by_side_max_change']:.3f}; all-off equals all-dead {s['all_off_equals_all_dead']}")
L += ['', '## Clusters of the mixed volume (k-means on ablation profiles, k=4)', '']
for r in R:
    lab = r['mixed_clusters']; L.append(f"- rep {r['rep']}: `{''.join('ABCD'[l] for l in lab)}` (layer 1 → 16); "
                                        f"{sum(r['mixed_cluster_runs'].values())} contiguous runs vs {r['random_order_runs_mean']:.1f} for random order")
L += ['', '### Deleting one cluster (rise in % wrong over the intact mixed volume; control = same number of random layers, median of 10)', '',
      '| rep | cluster | layers | still | osc | ship | soup | control still | control osc | control ship |', '|---|---|---|---|---|---|---|---|---|---|']
for r in R:
    base = r['parents']['mixed']['act']
    for name, d in r['delete'].items():
        c, lay = name.split(' ', 1)
        L.append(f"| {r['rep']} | {c} | {lay.strip('()').replace('layers ', '')} | " + ' | '.join(f"{d['score']['act'][f] - base[f]:+.2f}" for f in ['still', 'osc', 'ship', 'soup'])
                 + ' | ' + ' | '.join(f"{d['random_same_size_act'][f] - base[f]:+.2f}" for f in ['still', 'osc', 'ship']) + ' |')
L += ['', '## Healing controls: single parents healed (biases + read-out, 300 steps, mixed scenes)', '', HDR]
for f in ['still', 'osc', 'ship']: row(f'{f} healed', lambda r, f=f: r['heal_single'][f]['act'])
pairs = [('still', 'osc'), ('still', 'ship'), ('osc', 'ship')]; offs = [0, 2, 4, 8, 12, 16]
L += ['', '## Overlays: error on the mixed test set (and soup) vs offset', '',
      '| pair | offset | raw mixed | healed mixed | healed soup |', '|---|---|---|---|---|']
for a, b in pairs:
    for k in offs:
        g = lambda r: r['overlay'][f'{a}+{b}@{k}']
        L.append(f"| {a}+{b} | {k} | {med([g(r)['raw']['act']['mixed'] for r in R])} | {med([g(r)['healed']['act']['mixed'] for r in R])} | {med([g(r)['healed']['act']['soup'] for r in R])} |")
L += ['', '### All three families', '', HDR]
for key, name in [('all3@0', 'superposed (offset 0), raw'), ('all3@side', 'side by side (48 layers), raw')]:
    row(name, lambda r, key=key: r['overlay'][key]['raw']['act'])
for key, name in [('all3@0', 'superposed, healed'), ('all3@side', 'side by side, healed')]:
    row(name, lambda r, key=key: r['overlay'][key]['healed']['act'])
row('jointly trained mixed parent', lambda r: r['parents']['mixed']['act'])
L += ['', '## Cut and paste', '', '| rep | operation | raw mixed | healed mixed | healed still | healed osc | healed ship |', '|---|---|---|---|---|---|---|']
for r in R:
    for name, d in r['paste'].items():
        L.append(f"| {r['rep']} | {name} | {d['raw']['act']['mixed']:.2f} | " + ' | '.join(f"{d['healed']['act'][f]:.2f}" for f in ['mixed', 'still', 'osc', 'ship']) + ' |')
open('results/summary.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L).encode('ascii', 'replace').decode())

# Figure 1: overlay error on mixed scenes vs offset, one panel per pair
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': GREY, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2})
fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
mixed_joint = np.median([r['parents']['mixed']['act']['mixed'] for r in R])
for ax, (a, b) in zip(axs, pairs):
    for kind, col, lab in [('raw', ORANGE, 'raw (just assembled)'), ('healed', BLUE, 'healed (biases + read-out)')]:
        Y = np.array([[r['overlay'][f'{a}+{b}@{k}'][kind]['act']['mixed'] for k in offs] for r in R])
        for y in Y: ax.plot(offs, y, color=col, lw=0.8, alpha=0.35)
        ax.plot(offs, np.median(Y, 0), color=col, lw=2, marker='o', ms=4, label=lab)
    best_single = min(np.median([r['heal_single'][f]['act']['mixed'] for r in R]) for f in (a, b))
    ax.axhline(best_single, color=GREY, lw=1.2, ls='--', label='better of the two parents alone, healed')
    ax.axhline(mixed_joint, color=INK2, lw=1.2, ls=':', label='one volume trained on all three families')
    ax.set_title(f'{a} + {b}', color=INK, fontsize=10); ax.set_xticks(offs)
    ax.grid(axis='y', color='#e6e6e6', lw=0.6); ax.spines[['top', 'right']].set_visible(False); ax.set_xlim(-0.8, 16.8)
axs[0].set_ylabel('% wrong on active cells, mixed scenes'); axs[2].legend(frameon=False, fontsize=8, loc='upper right')
fig.supxlabel('offset of the second volume in layers (0 = superposed, 16 = side by side)', color=INK2, fontsize=9)
fig.suptitle(f'Overlaying two family volumes: thick line = median, thin lines = the {n} replicates', color=INK, fontsize=10)
fig.tight_layout(); fig.savefig('results/fig_overlay.png', dpi=150)

# Figure 2: ablation profiles of the mixed volume, one heatmap per replicate
fig, axs = plt.subplots(1, n, figsize=(2.3 * n + 1, 4.6), squeeze=False); axs = axs[0]
vmax = max(np.max(r['profiles']['mixed']) for r in R)
for ax, r in zip(axs, R):
    pr = np.maximum(np.array(r['profiles']['mixed']), 0)
    im = ax.imshow(pr, cmap='Blues', vmin=0, vmax=vmax, aspect='auto')
    ax.set_xticks(range(3)); ax.set_xticklabels(['still', 'osc', 'ship']); ax.set_yticks(range(16)); ax.set_yticklabels([f"{i + 1} {'ABCD'[l]}" for i, l in enumerate(r['mixed_clusters'])], fontsize=7)
    ax.set_title(f"rep {r['rep']} (seed {r['seeds']['mixed']})", fontsize=9, color=INK)
axs[0].set_ylabel('layer (depth) and its cluster')
fig.colorbar(im, ax=list(axs), shrink=0.8, label='rise in % wrong when the layer is off')
fig.suptitle('Mixed volume: what each layer is needed for', color=INK, fontsize=10)
fig.savefig('results/fig_profiles.png', dpi=150, bbox_inches='tight'); print('figures written')
