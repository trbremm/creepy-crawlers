"""Tables from the result files: python graft/summary.py > graft/results/summary.md"""
import glob, json, math, os
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
rows = []
for f in sorted(glob.glob(HERE + "/beat_*.json")):
    rows += json.load(open(f))["rows"]
arms = list(dict.fromkeys(r["arm"] for r in rows))
bands = [("2-4", lambda d: d <= 4), ("5-16", lambda d: 5 <= d <= 16), ("20-50", lambda d: 20 <= d <= 50), ("64-97", lambda d: d >= 64), ("all", lambda d: True)]
names = {"bare": "no graft", "value_shared_oracle": "value port: perfect 'now' × one shared direction (block 1, 16×)",
         "value_token_rings": "value port told the word (last layer; ceiling, a leak by design)",
         "index_oracle": "index port, true period", "index_rings": "**index port, rings 9 + 11 (20 cells)**",
         "index_counter": "index port, counter (101 cells)", "index_small_rings": "index port, rings 4 + 5 (9 cells, beats to 20)",
         "index_rings_now": "index port, only at the 'now' position", "index_rings_all": "index port, every earlier match (a mean)",
         "index_scrambled": "control: scrambled entries", "index_wrong_lag": "control: wrong distance", "index_random_place": "control: random place"}
print("## Whole cycles right, by beat length (TEST pairs; %d streams per arm)\n" % len([r for r in rows if r["arm"] == arms[0]]))
print("| arm | " + " | ".join(b for b, _ in bands) + " | accent surprise, bits | base surprise, bits |")
print("|---|" + "---|" * (len(bands) + 2))
for a in arms:
    rs = [r for r in rows if r["arm"] == a]
    cells = ["%.3f" % np.nanmean([r["cycles"] for r in rs if f(r["d"])]) for _, f in bands]
    print("| %s | %s | %.2f | %.3f |" % (names.get(a, a), " | ".join(cells), np.nanmean([r["acc_bits"] for r in rs]), np.nanmean([r["base_bits"] for r in rs])))

print("\n## Bits per cycle: what the model still has to guess\n")
print("| beat d | log2 d | no graft | rings | value port told the word |")
print("|---|---|---|---|---|")
for d in sorted({r["d"] for r in rows}):
    def per(a):
        rs = [r for r in rows if r["arm"] == a and r["d"] == d]
        return np.mean([r["acc_bits"] + (d - 1) * r["base_bits"] for r in rs])
    print("| %d | %.2f | %.2f | %.2f | %.2f |" % (d, math.log2(d), per("bare"), per("index_rings"), per("value_token_rings")))

same = sum(1 for a, b in zip([r for r in rows if r["arm"] == "index_rings"], [r for r in rows if r["arm"] == "index_counter"])
           if abs(a["acc_bits"] - b["acc_bits"]) < 1e-9 and a["cycles"] == b["cycles"])
print("\nRings and counter give identical scores on %d of %d streams.\n" % (same, len([r for r in rows if r["arm"] == "index_rings"])))

lf = sorted(glob.glob(HERE + "/lora_pool_seed*.json")) + sorted(glob.glob(HERE + "/lora_calib_seed?.json"))
if lf:
    print("## Trained LoRA (rank 8, 1,200 steps, periods 2-16), whole cycles right on the TEST pairs\n")
    print("| run | numbers trained | 2-4 | 5-16 | 20-50 | 64-97 |")
    print("|---|---|---|---|---|---|")
    for f in lf:
        j = json.load(open(f))
        t = {int(k): v for k, v in j["test"].items()}
        cells = ["%.3f" % np.mean([v["cycles"] for d, v in t.items() if fn(d)]) for _, fn in bands[:4]]
        print("| %s seed %d | %d | %s |" % (j.get("words", "calib"), j["seed"], j["numbers"], " | ".join(cells)))
for name in ["speak", "window"]:
    f = HERE + "/probe_%s.json" % name
    if os.path.exists(f):
        print("\n## Probe: %s\n" % name)
        for r in json.load(open(f)):
            print("- " + ", ".join("%s %s" % (k, ("%.3f" % v if isinstance(v, float) else v)) for k, v in r.items() if k != "sample"))
