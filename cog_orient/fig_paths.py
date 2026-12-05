import os, numpy as np, torch, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.environ.setdefault("RULE_INIT", "1.0")
import orient as o
HERE = os.path.dirname(os.path.abspath(__file__))
TXT, TXT2, GRID, PATH = "#191919", "#666666", "#e6e6e6", "#b5b5b5"
BLUE, ORANGE = "#257de0", "#f47230"
rng = np.random.default_rng(0)
models = []
for lobe, tag, seed, name in [("gru", "_fig", 0, "GRU, absolute"), ("relwin", "_fig", 0, "Relative window"),
                              ("V2", "_fig", 2, "Canals at 0°, 90°"), ("V8", "_fig", 2, "Push-pull canals\n0°, 90°, 180°, 270°")]:
    m = o.build(lobe, rng); m.load_state_dict(torch.load(f"{HERE}/results/{lobe}{tag}_s{seed}.pt")); m.eval()
    models.append((lobe, name, m))
L = 40
def path(gdir, g):
    p0 = np.array([0.0, 0.0]); v0 = np.array([np.cos(np.radians(40)), np.sin(np.radians(40))]) * 0.8
    gd = np.array(gdir, float); gd /= np.linalg.norm(gd)
    t = np.arange(L + o.H) * o.DT
    true = p0 + v0 * t[:, None] + 0.5 * g * gd * t[:, None] ** 2
    obs = true + np.random.default_rng(1).normal(0, o.NOISE, true.shape)
    return obs.astype(np.float32), true.astype(np.float32)
cols = [("Falls (trained)", (0, -1), 1.0), ("Gravity 2.5", (0, -1), 2.5), ("Gravity sideways", (1, 0), 1.0), ("Gravity up", (0, 1), 1.0)]
ts = list(range(o.W - 1, L, 4))
fig, axes = plt.subplots(len(models), len(cols), figsize=(14, 12))
for j, (title, gdir, g) in enumerate(cols):
    obs, true = path(gdir, g)
    for i, (lobe, name, m) in enumerate(models):
        ax = axes[i, j]; c = ORANGE if lobe == "V8" else BLUE
        ax.plot(true[:, 0], true[:, 1], color=PATH, lw=2, zorder=1)
        with torch.no_grad():
            if lobe == "gru":
                d = m(torch.tensor(obs[None, :L]))[0].numpy(); preds = [obs[t] + d[t] for t in ts]
            else:
                rel = np.stack([obs[t - o.W + 1:t + 1] - obs[t] for t in ts])
                d = m(torch.tensor(rel) * o.SCALE).numpy() / o.SCALE; preds = [obs[t] + d[k] for k, t in enumerate(ts)]
        err = []
        for t, p in zip(ts, preds):
            tr = true[t + o.H]; err.append(np.linalg.norm(p - tr))
            ax.plot([tr[0], p[0]], [tr[1], p[1]], color=c, lw=1.2, alpha=0.7, zorder=2)
            ax.scatter([tr[0]], [tr[1]], s=40, facecolor="white", edgecolor=TXT, lw=1.3, zorder=3)
            ax.scatter([p[0]], [p[1]], s=40, color=c, edgecolor="white", lw=1.5, zorder=4)
        ax.set_aspect("equal", adjustable="datalim"); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
        for s in ax.spines.values(): s.set_visible(False)
        ax.tick_params(colors=TXT2, length=0, labelsize=8)
        ax.text(0.02, 0.03, f"mean error {np.mean(err):.2f}", transform=ax.transAxes, color=TXT, fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5))
        if i == 0: ax.set_title(title, color=TXT, fontsize=12, loc="left")
        if j == 0: ax.set_ylabel(name, color=TXT, fontsize=11)
fig.suptitle("Where each lobe thinks the dot will be 0.5 s later (filled), against where it really is (ring)",
             x=0.01, ha="left", color=TXT, fontsize=13)
fig.text(0.01, 0.01, "Gray: the true path, launched up and to the right. One prediction every 4 steps, each joined to its true point. "
         "Training gravity always pointed down. One trained seed per lobe.", color=TXT2, fontsize=9)
fig.tight_layout(rect=(0, 0.02, 1, 0.97)); fig.savefig(f"{HERE}/fig_paths.png", dpi=110, facecolor="white")
