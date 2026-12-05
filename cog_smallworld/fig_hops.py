"""Error vs input->read-out hop count, one dot per run (smallworld + reused cog_orient V4/V6)."""
import json, glob, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(HERE, "..", "cog_orient", "results")
ex = ["steady", "falls", "shift3", "g2.5", "speed2", "steps80", "side", "up", "diag"]
V6H = [3.125, 3.75, 3.5]
L = [("V4", "ordered sheet (V4)", "#257de0", "s"), ("S0", "+ empty shortcut slot", "#6a4ce2", "s"),
     ("S20loc", "+35 local links", "#f2a600", "D"), ("S1", "+2 long links (1%)", "#ee7fac", "o"),
     ("S5", "+9 long links (5%)", "#00b894", "o"), ("S20", "+35 long links (20%)", "#f47230", "o"),
     ("NEAR", "read-out moved near inputs", "#008a17", "^"), ("V6", "fully shuffled (V6)", "#ec4647", "v")]
fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
for ax, (title, f) in zip(axs, [("mean error over 9 exams", lambda r: np.mean([r["err"][k] for k in ex])), ("falls exam", lambda r: r["err"]["falls"])]):
    for l, name, c, m in L:
        fs = sorted(glob.glob(f"{OLD}/{l}_final_s[0-9].json")) if l in ("V4", "V6") else sorted(glob.glob(f"{HERE}/results/{l}_s[0-9].json"))
        R = [json.load(open(p)) for p in fs]
        if not R: continue
        x = [np.mean(r["dist"]) if "dist" in r else (13.5 if l == "V4" else V6H[r["seed"]]) for r in R]
        jitter = {"V4": -0.25, "S0": 0.25}.get(l, 0)
        ax.scatter(np.array(x) + jitter, [f(r) for r in R], s=60, c=c, marker=m, edgecolors="white", linewidths=1.5, label=name, zorder=3)
    ax.set_title(title, fontsize=11, loc="left"); ax.set_xlabel("mean hops from input cells to read-out cell (20 settles available)")
    ax.set_ylabel("error (mean distance)"); ax.grid(alpha=0.25); ax.spines[["top", "right"]].set_visible(False)
axs[0].legend(fontsize=8, frameon=False, loc="upper left")
fig.suptitle("Shorter paths to the read-out, lower error (3 seeds per lobe, one dot per run)", fontsize=12, x=0.01, ha="left")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_hops.png"), dpi=130)
