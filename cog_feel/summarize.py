"""Pilot / main summary for feel.py results."""
import json, glob, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1] if len(sys.argv) > 1 else ""
LEARN = ["A_steady", "B_falls", "C_anydir", "D_strong", "side", "up", "diag", "g2.5"]
for f in sorted(glob.glob(os.path.join(HERE, "results", f"*{tag}_s*.json"))):
    d = json.load(open(f)); print(f"\n== {d['cond']} seed {d['seed']} ({d['secs']} s)")
    for lobe, L in d["lobes"].items():
        ex = L["exam"]; m = np.mean([ex[k] for k in LEARN])
        stalled = ex["A_steady_rel"] > 0.9 and ex["B_falls_rel"] > 0.9
        print(f"  {lobe:6s} restarts {L['restarts']}  noiseTV practised after 1000: {L['share_after1000']['E_noiseTV']:.0%}"
              f" (chosen {L['chosen_after1000']['E_noiseTV']:.0%})  mean learnable error {m:.3f}  stalled {stalled}")
        print("         practice share: " + " ".join(f"{k[0]}{v:.0%}" for k, v in L["share"].items()))
        print("         exams: " + " ".join(f"{k} {ex[k]:.2f}" for k in LEARN))
    print("  switch exam (after the switch): " + " ".join(f"{k} {v['after']:.3f}" for k, v in d["switch"].items()))
