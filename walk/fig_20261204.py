"""Summary figure of the 2026-12-04 results: link ablations, hub vs controls, hub lesion maps, way home.
  python fig_20261204.py  -> results/fig_20261204.png"""
import os, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); R = f'{HERE}/results'
J = lambda f: json.load(open(f'{R}/{f}.json'))
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
C = ['#257de0', '#f47230', '#00b894', '#6a4ce2']
plt.rcParams.update({'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': '#bbbbbb'})
fig = plt.figure(figsize=(13, 9)); gs = fig.add_gridspec(2, 2, hspace=0.45, wspace=0.42, left=0.11, right=0.98, top=0.87, bottom=0.07)
rng = np.random.default_rng(0)


def tidy(ax):
    ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)


# 1. link ablations
ax = fig.add_subplot(gs[0, 0]); tidy(ax)
conds = [('', 'no link'), ('_comm', 'link, 1-step delay'), ('_comm_now', 'link, no delay'), ('_comm_inhib', 'link, inhibit only')]
for ti, (task, wire, lab) in enumerate((('seek', 'cross', 'seek (crossed)'), ('avoid', 'same', 'avoid (uncrossed)'))):
    for ci, (suf, cl) in enumerate(conds):
        v = [J(f'cross_{task}_{wire}_pos_{s}{suf}')['test']['dot']['score'] for s in (1, 2, 3)]; x = ti * 5 + ci
        ax.bar(x, np.mean(v), 0.8, color=C[ci], alpha=0.35, label=cl if ti == 0 else None); ax.scatter(x + rng.uniform(-0.15, 0.15, 3), v, s=22, color=C[ci], zorder=3, edgecolor='white', lw=0.8)
ax.set_xticks([1.5, 6.5], ['seek (crossed wiring)', 'avoid (uncrossed wiring)']); ax.set_ylabel('metres gained (dot, 100 worlds)'); ax.set_ylim(15, 32)
ax.legend(frameon=False, ncol=2, loc='upper left', fontsize=8)
ax.set_title('Link between the brain halves: it only has to exist\nbars = mean, dots = the 3 seeds', loc='left', fontsize=10)

# 2. hub vs controls
ax = fig.add_subplot(gs[0, 1]); tidy(ax)
H = [J(f'hub_{s}')['test'] for s in (1, 2, 3)]
rows = [('hub after evolution', [h['hub'] for h in H]), ('hub, copy only', [h['hub_copy_only'] for h in H]), ('hand switch', [H[0]['hand_switch']]),
        ('learned chooser (v2)', [H[0]['learned_chooser_arbiter_3_v2']]), ('only seek+flee+avoid', [H[0]['seek_flee_avoid']])]
for i, (lab, qs) in enumerate(rows):
    col = C[0] if i < 2 else INK2
    for j, q in enumerate(qs):
        y = i + (j - (len(qs) - 1) / 2) * 0.22; ax.errorbar(q['fair'], y, xerr=q['sem'], fmt='o', color=col, ms=6, capsize=0, lw=1.5)
        ax.text(q['fair'] + q['sem'] + 0.25, y, f"{q['fair']:.1f}  (caught {q['caught']:.0%})", va='center', fontsize=7.5, color=INK2)
ax.set_yticks(range(len(rows)), [r[0] for r in rows]); ax.invert_yaxis(); ax.set_xlim(0, 17); ax.grid(axis='x', color=GRID); ax.grid(axis='y', visible=False)
ax.set_xlabel('points per 60 s day if alive at the end (30 worlds, ± SEM)')
ax.set_title('The hub matches the hand switch, does not beat it\nhub rows: one dot per seed; the hubs get caught far more often', loc='left', fontsize=10)

# 3. hub lesion maps
ax = fig.add_subplot(gs[1, 0])
M = np.array([[q['score'] for q in J(f'hub_{s}')['lesion']] for s in (1, 2, 3)]); full = [h['hub']['fair'] for h in H]
im = ax.imshow(M, cmap='Blues', vmin=0, vmax=12, aspect='auto')
for i in range(3):
    for j in range(24): ax.text(j, i, f'{M[i, j]:.0f}', ha='center', va='center', fontsize=7, color='white' if M[i, j] > 7 else INK)
ax.set_yticks(range(3), [f'hub {s} (intact {f:.1f})' for s, f in zip((1, 2, 3), full)]); ax.set_xticks(range(0, 24, 2)); ax.set_xlabel('first of the 6 neighbouring ring units silenced (the ring wraps round)')
ax.tick_params(length=0); [sp.set_visible(False) for sp in ax.spines.values()]
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.outline.set_visible(False); cb.set_label('score with that stretch silenced')
ax.set_title('Hub lesion maps: each hub has its own essential stretch (pale = near 0)\n10 worlds per cell, so single cells are noisy', loc='left', fontsize=10)

# 4. way home
ax = fig.add_subplot(gs[1, 1]); tidy(ax)
groups = [('', '24 units, noise on units (before)'), ('_n48', '48 units'), ('_nonoise', '24 units, no noise')]
for gi, (suf, lab) in enumerate(groups):
    for s in (1, 2, 3):
        d = J(f'mem_home_gate_{s}{suf}')['test'] if 'test' in J(f'mem_home_gate_{s}{suf}') else J(f'mem_home_gate_{s}{suf}'); T = d['longest_trained_s']
        ax.plot([T, 2 * T, 4 * T], [d['deg_at_1x'], d['deg_at_2x'], d['deg_at_4x']], '-o', color=C[gi], ms=4, lw=1.5, alpha=0.85, label=lab if s == 1 else None)
        ax.scatter([T], [d['deg_at_1x']], s=60, facecolor='white', edgecolor=C[gi], zorder=4, lw=1.5)
ax.set_xscale('log', base=2); ax.set_xticks([8, 15, 30, 60, 120], ['8', '15', '30', '60', '120']); ax.set_xlabel('walk length (s), log scale; open circle = longest walk it was trained on')
ax.set_ylabel('error pointing home (degrees)'); ax.set_ylim(0, 70); ax.legend(frameon=False, loc='upper left', fontsize=8)
ax.set_title('Way home: bigger or quieter lobes earn longer walks\nbut all drift: the error grows with the walk (3 seeds each)', loc='left', fontsize=10)

fig.suptitle('2026-12-04: link ablations, the hub, and the way-home memory', fontsize=12, x=0.02, y=0.98, ha='left')
out = f'{R}/fig_20261204.png'; fig.savefig(out, dpi=110, facecolor='white'); print(out)
