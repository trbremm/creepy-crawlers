"""Figure of the arena runs: python arena_plot.py -> results/arena/arena_history.png (moving average over 25 generations)."""
import json, glob, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); W = 25
import sys
ISL = len(sys.argv) > 1 and sys.argv[1] == 'islands'
RUNS = [('arena_legs_p1_1', 'seed 1, learning', '#257de0'), ('arena_legs_p1_2', 'seed 2, learning', '#f47230'),
        ('arena_legs_p1_3', 'seed 3, learning', '#00b894'), ('arena_legs_p0_1', 'seed 1, no lifetime learning', '#6a4ce2')]
if ISL:
    RUNS = [('isl_open_p1_1_x', 'open', '#257de0'), ('isl_forest_p1_1_x', 'forest', '#f47230'), ('isl_maze_p1_1_x', 'maze', '#00b894'), ('isl_bridges_p1_1_x', 'bridges', '#6a4ce2')]
def load(n):
    R = {}
    for l in open(f'{HERE}/results/arena/{n}.jsonl'):
        q = json.loads(l)
        if 'migration' not in q: R[q['gen']] = q          # keep the last line per generation (resumed runs)
    return [R[g] for g in sorted(R)]
PAN_ISL = [('Kills per generation (of 30 spiders)', lambda q: q['kills']), ('Food items eaten per generation', lambda q: q['food']),
       ('Gate weight on "food" (top 3)', lambda q: q['gate_top3']['food']), ('Gate weight on "avoid" + "hug" (top 3)', lambda q: q['gate_top3']['avoid'] + q['gate_top3']['hug']),
       ('Pit deaths per generation', lambda q: q['pit']), ('Score of the top 3', lambda q: q['top3'])]
PAN = [('Kills per generation (of 30 spiders)', lambda q: q['kills']), ('Food items eaten per generation', lambda q: q['food']),
       ('Gate weight on "hunt" (top 3)', lambda q: q['gate_top3']['hunt']), ('Score of the top 3', lambda q: q['top3']),
       ('Evolved lifetime learning rate (median)', lambda q: q['eta'])]
PAN = PAN_ISL if ISL else PAN
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#999999', 'axes.labelcolor': '#191919', 'xtick.color': '#666666', 'ytick.color': '#666666'})
fig, ax = plt.subplots(len(PAN), 1, figsize=(8, 2.2 * len(PAN) + 0.6), sharex=True)
for n, lab, c in RUNS:
    R = load(n); g = np.array([q['gen'] for q in R])
    for a, (t, f) in zip(ax, PAN):
        y = np.array([f(q) for q in R], float); ys = np.convolve(y, np.ones(W) / W, 'valid'); a.plot(g[W - 1:], ys, color=c, lw=2, label=lab)
for a, (t, _) in zip(ax, PAN):
    a.set_title(t, loc='left', fontsize=10, color='#191919'); a.grid(axis='y', color='#e6e6e6', lw=0.8); a.spines[['top', 'right']].set_visible(False)
fig.legend(*ax[0].get_legend_handles_labels(), frameon=False, ncol=4, fontsize=8, loc='upper left', bbox_to_anchor=(0.01, 0.975)); ax[-1].set_xlabel('generation')
fig.suptitle(('Island run: 4 worlds with migration every 25 generations' if ISL else 'Spider arena, 4 runs') + f' (moving average over {W} generations)', x=0.01, ha='left', fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.955)); fig.savefig(f'{HERE}/results/arena/' + ('islands/islands_history.png' if ISL else 'arena_history.png'), dpi=110); print('ok')
