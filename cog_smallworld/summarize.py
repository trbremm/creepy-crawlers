import json, glob, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, "..", "cog_orient", "results")
ex = ["steady", "falls", "shift3", "g2.5", "speed2", "steps80", "side", "up", "diag"]
names = {"V4": "V4 ordered sheet (cog_orient)", "V6": "V6 shuffled sheet (cog_orient)", "S0": "S0 sheet + empty shortcut slot",
         "S1": "S1 +2 long links (1%)", "S5": "S5 +9 long links (5%)", "S20": "S20 +35 long links (20%)",
         "S20loc": "S20loc +35 local links", "NEAR": "NEAR read-out moved next to inputs",
         "LF": "LF learned soft fold", "F2": "F2 top-2 learned contacts", "F9": "F9 top-9 learned contacts",
         "NEARS1": "NEARS1 moved read-out + 2 random long links", "R40": "R40 ordered sheet, 40 settles"}
def load(l):
    fs = sorted(glob.glob(f"{OLD}/{l}_final_s[0-9].json")) if l in ("V4", "V6") else sorted(glob.glob(f"{HERE}/results/{l}_s[0-9].json"))
    return [json.load(open(f)) for f in fs]
M = lambda r: float(np.mean([r["err"][k] for k in ex]))
rows = {}
print("| Lobe (n) | hops (mean per seed) | mean9 | " + " | ".join(ex) + " |"); print("|---" * (len(ex) + 3) + "|")
for l in names:
    R = load(l)
    if not R: continue
    rows[l] = R
    cell = lambda v: f"{min(v):.2f}" if max(v) - min(v) < 0.005 else f"{min(v):.2f}–{max(v):.2f}"
    hops = ", ".join(f"{np.mean(r['dist']):.1f}" for r in R) if "dist" in R[0] else "soft" if l == "LF" else {"V4": "13.5", "V6": "3.1, 3.8, 3.5"}[l]
    print(f"| {names[l]} ({len(R)}) | {hops} | {cell([M(r) for r in R])} | " + " | ".join(cell([r['err'][k] for r in R]) for k in ex) + " |")
print()
mean = lambda l, f: float(np.mean([f(r) for r in rows[l]]))
if "V4" in rows and "V6" in rows:
    for nm, f in [("mean9", M), ("falls", lambda r: r["err"]["falls"]), ("g2.5", lambda r: r["err"]["g2.5"])]:
        g4, g6 = mean("V4", f), mean("V6", f)
        print(f"gap closed on {nm} (V4 {g4:.3f} -> V6 {g6:.3f}): " + ", ".join(f"{l} {(g4 - mean(l, f)) / (g4 - g6):+.0%}" for l in rows if l not in ("V4", "V6")))
pts = [(np.mean(r["dist"]), M(r), l, r["seed"]) for l in ("S0", "S1", "S5", "S20", "S20loc") if l in rows for r in rows[l]]
if len(pts) > 3:
    rk = lambda v: np.array([np.mean([j for j, w in enumerate(sorted(v)) if w == x]) for x in v])   # average ranks for ties
    rho = np.corrcoef(rk([p[0] for p in pts]), rk([p[1] for p in pts]))[0, 1]
    print(f"\nSpearman(hops, mean9) over {len(pts)} shortcut-slot runs: rho={rho:.2f}")
    for p in sorted(pts): print(f"  {p[2]:7s} s{p[3]} hops={p[0]:5.2f} mean9={p[1]:.3f}")
