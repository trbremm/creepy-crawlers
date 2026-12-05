import json, glob, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
lobes = [("gru", "GRU, absolute"), ("relwin", "Relative window"), ("V2", "Canals at 0°, 90°"),
         ("V3", "Canals at 0°, 45°, 90°, 135°"), ("V4", "Time × order sheet"), ("V6", "Sheet, shuffled wiring"),
         ("V8", "Push-pull canals\n0°, 90°, 180°, 270°")]
exams = [("falls", "Falls (trained)"), ("g2.5", "Gravity 2.5"), ("side", "Gravity sideways"), ("up", "Gravity up"), ("diag", "Gravity diagonal")]
def load(l):
    R = [json.load(open(f)) for f in sorted(glob.glob(f"{HERE}/results/{l}_final_s*.json"))]
    return [r["err"] for r in R if not r["curve"] or r["curve"][-1][1] < 1.0]   # drop stalled seeds
data = {l: load(l) for l, _ in lobes}
fig, axes = plt.subplots(1, len(exams), figsize=(15, 4.6), sharey=True)
y = np.arange(len(lobes))[::-1]
for ax, (k, title) in zip(axes, exams):
    for yi, (l, _) in zip(y, lobes):
        v = [e[k] for e in data[l]]; c = ORANGE if l == "V8" else BLUE
        ax.plot([min(v), max(v)], [yi, yi], color=c, lw=2, solid_capstyle="round", zorder=2)
        ax.scatter(v, [yi] * len(v), s=46, color=c, edgecolor="white", linewidth=2, zorder=3)
    ax.set_title(title, color=TXT, fontsize=11, loc="left")
    ax.set_xlim(0, 0.5); ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=TXT2, length=0)
    ax.set_xlabel("error (distance)", color=TXT2, fontsize=9)
axes[0].set_yticks(y); axes[0].set_yticklabels([n for _, n in lobes], color=TXT, fontsize=10)
fig.suptitle("Prediction error 0.5 s ahead: one dot per seed, lower is better", x=0.01, ha="left", color=TXT, fontsize=13)
fig.text(0.01, 0.01, "Training gravity always pointed down, 0.5–1.5. Push-pull canals (orange): 2 of 3 seeds trained, the stalled seed is left out. "
         "Every other lobe: 3 of 3 seeds.", color=TXT2, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 0.95)); fig.savefig(f"{HERE}/fig_errors.png", dpi=130, facecolor="white")
