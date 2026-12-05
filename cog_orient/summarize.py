import json, glob, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
order = ["cv", "ca", "relwin", "gru", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9"]
names = {"cv": "Constant-velocity rule", "ca": "Constant-acceleration rule (fit)", "relwin": "Relative window MLP",
 "gru": "GRU, absolute", "V1": "V1 time line, joint 2D cells", "V2": "V2 time line, 2 canals (0, 90)",
 "V3": "V3 time line, 4 canals (0, 45, 90, 135)", "V4": "V4 time x order sheet, 2 canals",
 "V5": "V5 control: V4's cells on one axis", "V6": "V6 control: V4 shuffled wiring", "V7": "V7 control: V2 untied rules",
 "V8": "V8 time line, push-pull canals (0, 90, 180, 270)", "V9": "V9 sheet, push-pull canals"}
ex = ["steady", "falls", "shift3", "g2.5", "speed2", "steps80", "side", "up", "diag"]
print("| Lobe | " + " | ".join(ex) + " |"); print("|---" * (len(ex) + 1) + "|")
for l in order:
    fs = sorted(glob.glob(f"{HERE}/results/{l}_final_s*.json")) or sorted(glob.glob(f"{HERE}/results/{l}_s[0-9].json"))
    if not fs: continue
    R = [json.load(open(f))["err"] for f in fs]
    cell = lambda k: (f"{min(r[k] for r in R):.2f}" if abs(max(r[k] for r in R) - min(r[k] for r in R)) < 0.005
                      else f"{min(r[k] for r in R):.2f}–{max(r[k] for r in R):.2f}")
    print(f"| {names[l]} ({len(R)}) | " + " | ".join(cell(k) for k in ex) + " |")
    if l in ("V4", "V9") and "steady_shuffled" in R[0]:
        print(f"| {l} fed frames shuffled in time (leak check) | " + cell("steady_shuffled") + " | " + cell("falls_shuffled") + " |" + " |" * (len(ex) - 2))
