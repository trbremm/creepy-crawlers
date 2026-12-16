"""Read the saved behavior independently of the creature."""
from pathlib import Path
import gzip
import json
from statistics import mean

rows = json.loads(gzip.decompress((Path(__file__).parent/"result/results.json.gz").read_bytes()))
data = {(r["seed"], r["blocked"], r["mode"]): r for r in rows}
assert len(data) == len(rows) == 192
stages = ("immediate", "later", "wake", "rest", "replay", "prune", "both")
seeds = range(4101, 4133)
for cut in (False, True):
    for mode in ("normal", "shock", "reset"):
        group = [data[i, cut, mode] for i in seeds]
        base = [data[i, cut, "normal"] for i in seeds]
        for r, ref in zip(group, base):
            assert r["event"]["request"] == ref["event"]["request"]
            assert r["event"]["blocked"] == cut
            assert abs(r["event"]["push"]) == (.025 if mode=="normal" else 1.65)
            assert all(e["zone"] == 1 for e in r["delay"])
            if mode == "reset":
                assert r["immediate"]["credit"] == ref["immediate"]["credit"]
                assert r["immediate"]["target"] == data[r["seed"],cut,"shock"]["immediate"]["target"]
        print("blocked" if cut else "open", mode, "credit",round(mean(r["immediate"]["credit"] for r in group),4))
        for stage in stages:
            tests = [r[stage] for r in group]
            totals = [t["target"].count(1-r["event"]["side"]) for r,t in zip(group,tests)]
            assert all(n == t["avoid"] for n,t in zip(totals,tests))
            diffs = [n-r[stage]["avoid"] for n,r in zip(totals,base)]
            changes = sum(a!=b for r,t in zip(base,tests) for a,b in zip(r[stage]["neighbor"],t["neighbor"]))
            print(stage, sum(totals), sum(t["present"] for t in tests),
                  sum(d>0 for d in diffs), sum(d<0 for d in diffs), changes)
    for i in seeds:
        values = [data[i,cut,k]["both"]["avoid"] for k in ("normal","shock","reset")]
        if max(values)-min(values)>14:
            print(i,values)
same = [i for i in seeds if data[i,True,"shock"]["event"]["side"] == data[i,False,"shock"]["event"]["side"]]
print("Same initial turn",len(same),same)
for cut in (False,True):
    for mode in ("normal","shock","reset"):
        group = [data[i,cut,mode] for i in same]
        print(cut,mode, [sum(r[k]["avoid"] for r in group) for k in ("immediate","later","both")])
    for stage in ("later","both"):
        delta = [data[i,cut,"shock"][stage]["avoid"]-data[i,cut,"reset"][stage]["avoid"] for i in seeds]
        print("shock vs reset",cut,stage,sum(d>0 for d in delta),sum(d<0 for d in delta))
