"""Draw the learned folds: the 18 x 3 sheet (time left->right, order layers bottom->top), input cells, read-out,
and LF's top-9 contacts per seed (arrow: source -> target, thicker = larger gate). Contacts 1-2 (used by F2) in dark."""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); T, OR, W = 18, 3, 8
fig, axs = plt.subplots(3, 1, figsize=(10, 7.5))
for s, ax in enumerate(axs):
    p = os.path.join(HERE, "results", f"LF_s{s}.json")
    if not os.path.exists(p): continue
    r = json.load(open(p)); g = np.array(r["gates"])
    for t in range(T):
        for o in range(OR):
            c = "#257de0" if (o == 0 and t < W) else ("#ec4647" if (t, o) == (T - 1, 0) else "#d9d9d9")
            ax.scatter(t, o, s=110, c=c, zorder=3, edgecolors="white", linewidths=1.5)
    for i, (c, src) in enumerate(r["contacts"][:9]):
        (tt, to), (st, so) = divmod(c, OR), divmod(src, OR)
        ax.add_patch(FancyArrowPatch((st, so), (tt, to), connectionstyle="arc3,rad=-0.22", arrowstyle="-|>", mutation_scale=12,
                     lw=1 + 4 * g[c] / g.max(), color="#3d3d3d" if i < 2 else "#f47230", alpha=0.9, zorder=2))
    ax.set_xlim(-0.7, T - 0.3); ax.set_ylim(-0.6, OR + 2.8); ax.set_yticks(range(OR)); ax.set_ylabel("order")
    ax.set_title(f"seed {s}: top-9 learned contacts (top-2 dark), mean hops top-9 = {np.mean(r['dist_top9']):.1f}", fontsize=10, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
axs[-1].set_xlabel("time cell (blue = 8 input cells, oldest left; red = read-out)")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_fold.png"), dpi=130)
