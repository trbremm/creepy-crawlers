"""Score the main run (tag _main) against PREDICTIONS.md."""
import json, glob, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LEARN = ["A_steady", "B_falls", "C_anydir", "D_strong", "side", "up", "diag", "g2.5"]
R = {}
for f in glob.glob(os.path.join(HERE, "results", "*_main_s*.json")):
    d = json.load(open(f)); R[(d["cond"], d["seed"])] = d
conds = ["feel", "rr", "shuf", "rawcur"]; seeds = sorted({s for _, s in R})
def m(d, lobe): return np.mean([d["lobes"][lobe]["exam"][k] for k in LEARN])
def tv(d, lobe): return d["lobes"][lobe]["share_after1000"]["E_noiseTV"]
def stalled(d): e = d["lobes"]["V8"]["exam"]; return e["A_steady_rel"] > 0.9 and e["B_falls_rel"] > 0.9
lines = ["| cond | seed | TV share after 1000 (V8 / relwin) | mean learnable error V8 / relwin / both | V8 restarts | V8 stalled | switch after: best lobe / avg / comfort+surprise / comfort / shuffled |", "|---|---|---|---|---|---|---|"]
for c in conds:
    for s in seeds:
        if (c, s) not in R: continue
        d = R[(c, s)]; sw = d["switch"]; best = min(sw[k]["after"] for k in ["cv", "V8", "relwin"])
        lines.append(f"| {c} | {s} | {tv(d,'V8'):.0%} / {tv(d,'relwin'):.0%} | {m(d,'V8'):.3f} / {m(d,'relwin'):.3f} / {(m(d,'V8')+m(d,'relwin'))/2:.3f} | {d['lobes']['V8']['restarts']} | {stalled(d)} | "
                     f"{best:.3f} / {sw['mix_avg']['after']:.3f} / {sw['mix_feel']['after']:.3f} / {sw['mix_comfort']['after']:.3f} / {sw['mix_shuf']['after']:.3f} |")
print("\n".join(lines)); print()
both = lambda c, s: (m(R[(c, s)], "V8") + m(R[(c, s)], "relwin")) / 2
ok = lambda c: [s for s in seeds if (c, s) in R]
print("median learnable error (both lobes):", {c: round(float(np.median([both(c, s) for s in ok(c)])), 3) for c in conds})
print("median TV share after 1000 (both lobes):", {c: round(float(np.median([(tv(R[(c,s)],'V8')+tv(R[(c,s)],'relwin'))/2 for s in ok(c)])), 3) for c in conds})
P1 = sum(max(tv(R[('feel', s)], 'V8'), tv(R[('feel', s)], 'relwin')) <= 0.10 for s in ok('feel'))
P1b = sum((tv(R[('feel', s)], 'V8') + tv(R[('feel', s)], 'relwin')) / 2 <= 0.10 for s in ok('feel'))
P2 = sum(min(tv(R[('rawcur', s)], 'V8'), tv(R[('rawcur', s)], 'relwin')) >= 0.30 for s in ok('rawcur'))
P3 = sum(both('feel', s) <= 0.85 * both('rr', s) for s in seeds if ('feel', s) in R and ('rr', s) in R)
P4 = (sum(stalled(R[('rr', s)]) for s in ok('rr')), sum(stalled(R[('feel', s)]) for s in ok('feel')))
def p5(c, mode):
    n = 0
    for s in ok(c):
        sw = R[(c, s)]["switch"]; best = min(sw[k]["after"] for k in ["cv", "V8", "relwin"])
        n += sw[mode]["after"] <= 0.9 * min(best, sw["mix_avg"]["after"])
    return n
P6a = sum(abs(both('shuf', s) / both('rr', s) - 1) <= 0.10 for s in seeds if ('shuf', s) in R and ('rr', s) in R)
print(f"P1 feel TV share <=10% (both lobes): {P1}/{len(ok('feel'))}; (lobe average <=10%): {P1b}")
print(f"P2 rawcur TV share >=30% (both lobes): {P2}/{len(ok('rawcur'))}")
print(f"P3 feel >=15% better than rr: {P3}/{len(seeds)}")
print(f"P4 V8 stalled rr / feel: {P4}")
print(f"P5 comfort+surprise beats best lobe and avg by 10%: feel {p5('feel','mix_feel')}; shuffled comfort {p5('feel','mix_shuf')}")
print(f"P6 shuf within 10% of rr on learnable error: {P6a}/{len(seeds)}")
