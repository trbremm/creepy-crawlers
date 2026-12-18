"""Finite feeding assay for the arm-only Kraken."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from .kraken_routes import ROOT, run


def audit(folder):
    def read(name):
        return json.loads((folder / (name+".json")).read_bytes())
    summary = {}
    if read("genome")["version"] == 7:
        shots = [r for i in range(3) for r in read(f"mouth{i}")]
        summary = dict(offers=len(shots), overlaps=sum(bool(x["overlap"]) for x in shots),
                       touched=sum(x["longest"]>0 for x in shots), closest=min(x["closest"] for x in shots),
                       meals=sum(x["eaten"] for x in shots))
    else:
        for mode in ("live","frozen","empty","lean-live","lean-frozen","long-live","long-frozen"):
            runs = [read(mode+str(i)) for i in range(3)]
            lean = mode.startswith(("lean","long"))
            rounds = 64 if mode.startswith("long") else 32 if lean else 24
            cap = 0 if mode=="empty" else .15 if lean else .25
            early = 0
            totals = [0]*(rounds//8)
            for i,rec in enumerate(runs):
                if mode=="live" and not i:
                    assert read("film")["result"] == rec
                if rounds == 64:
                    assert rec["timeline"][:32] == read(mode.replace("long","lean")+str(i))["timeline"]
                energy=rec["initial"]
                assert 0 < energy <= .86
                assert rec["ticks"] <= rounds*241
                assert rec["ticks"] == rounds*241 or rec["final"] == 0
                assert len(rec["timeline"]) == (rec["ticks"]+240)//241
                income=0
                for k,r in enumerate(rec["timeline"]):
                    assert r["k"]==k and r["start"]==energy
                    val=r.get("intake",0)
                    assert 0 <= val <= cap and 0 <= r["end"] <= 1
                    assert r["end"] <= energy+val+1e-10
                    if mode.endswith("frozen"):
                        assert abs(r["retention"]-.96)<1e-10
                    if r["result"]!="-":
                        assert r["touch"] >= 0 and r["at"]>=r["touch"]+4
                        slots={h//8 for h in r["hits"]}
                        if len(slots)==1:
                            edible=next(iter(slots))*2-1==r["edible"]
                            assert r["result"]==("+" if edible else "x")
                        else:
                            assert r["result"]=="="
                    if val:
                        assert r["result"]=="+" and r["hits"]
                        early+=int(r["touch"]==0)
                        totals[k//8]+=1
                    income+=val
                    energy=r["end"]
                assert energy==rec["final"] and income==rec["absorbed"]
                assert abs(energy-rec["initial"]-income+rec["spent"])<1e-8
                assert rec["meals"]==sum("intake" in r for r in rec["timeline"])
            summary[mode]=dict(meals=[r["meals"] for r in runs],by_season=totals,early_meals=early,
                               final=[r["final"] for r in runs],ticks=[r["ticks"] for r in runs])
    print(summary)
    (folder/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")


def grow(folder, version=8):
    assert version in (7,8)
    folder.mkdir(parents=True,exist_ok=False)
    g=json.loads((ROOT/"kraken/results/retention-v2/genome.json").read_bytes())
    g["version"]=version
    (folder/"genome.json").write_text(json.dumps(g,indent=2)+"\n")
    with ThreadPoolExecutor(3) as pool:
        for job in (["mouth"] if version==7 else ["feed","lean","longFeed"]):
            list(pool.map(lambda i: run(folder,job,i),range(3)))
    if version==8:
        run(folder,"filmFeed",0)
    audit(folder)


if __name__=="__main__":
    grow(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv)>2 else 8)
