"""Print paired comparisons and controls from the saved evidence."""
import json
from pathlib import Path
from statistics import median

d = json.loads(Path(__file__).with_name("fresh.json").read_bytes())
lives = list(d["lives"].values())
for name in ("fine","broad","staged","flat"):
    s = d["scores"][name]
    print(name, s["violations"])
    for k in ("full","partial","double","familiar"):
        row = s[k]
        print(k,row["correct"],row["nearer"],row["ties"],*map(lambda v:round(v,6),row["rms"]))
    print("staged minus",name,s["partial"]["staged_minus_arm"],s["partial"]["win_tie_loss"])
    print("lags", [sum(r["arms"][name]["singles"][i]["correct"] for r in lives) for i in range(5)])
for name in ("fine","staged"):
    peaks = [p["straight"]*1000 for r in lives for p in r[name]["probes"][1:]]
    print(name,len(peaks),sum(p>1e-7 for p in peaks),median(peaks),max(peaks))
for cols in ([0],range(1,6),[6]):
    checks = [r["controls"][i] for r in lives for i in cols]
    print({k:sum(c[k]["correct"] for c in checks) for k in ("normal","one","two","straight","blank","wrong")})
    print("exchange",sum(c["exchanged_correct"] for c in checks),max(c["felt_change"] for c in checks))
    assert all(c["blank"]["ties"]==c["straight"]["ties"]==30 for c in checks)
assert all(r["arms"]["material"]==r["arms"]["staged"] and r["arms"]["flat4"]==r["arms"]["flat"] for r in lives)

extra = json.loads(Path(__file__).with_name("flat-check.json").read_bytes())
peaks = [p["straight"]*1000 for r in extra.values() for p in r["live"]["probes"][1:]]
print("flat",len(peaks),sum(p>1e-7 for p in peaks),median(peaks))
for cols in ([0],range(1,6),[6]):
    checks = [r["controls"][i] for r in extra.values() for i in cols]
    print({k:sum(c[k]["correct"] for c in checks) for k in ("normal","one","two","wrong")})
    print("exchange",sum(c["exchanged_correct"] for c in checks),max(c["felt_change"] for c in checks))
    assert all(c["blank"]["ties"]==c["straight"]["ties"]==30 for c in checks)
