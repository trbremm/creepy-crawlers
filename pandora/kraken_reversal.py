"""Within-life reversal, training duration and energy controls for version 7."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
from .kraken_routes import ROOT, run


def phase(h, key="probes"):
    return all((p["level"]-.96)*p["phase"] > 0 for p in h[key])


def switch(block, key="probes"):
    # First sustained crossing through the end of the observation.
    return next((i+1 for i in range(len(block))
                 if all(phase(h,key) for h in block[i:])), None)


def contact(rows):
    correct = [r for r in rows if r["target"] == r["first"] and r["at"] > 0]
    return dict(n=len(rows), first=len(correct), held=sum(r["held"] >= 25 for r in correct),
                misses=sum(r["at"] < 0 for r in rows), overlap=sum(r["at"] == 0 for r in rows),
                valve=sum((r["flow"][6]-r["flow"][1])*r["target"] > 0 for r in rows))


def audit(folder):
    def load(stem):
        return [r for i in range(3) for r in json.loads((folder / f"{stem}{i}.json").read_bytes())]
    main, dose, fuel = map(load, ("life", "dose", "fuel"))
    assert len(main) == len(fuel) == 6 and len(dose) == 12
    summary = {"series": [], "switches": {}, "contacts": {}}
    for n in range(20):
        hs = [r["history"][n] for r in main]
        summary["series"].append(dict(lesson=n+1,
            preflash=sum(h["side"]*h["drive"] > 0 for h in hs),
            both=sum(phase(h) for h in hs),
            signs=sum(y["drive"]*y["target"] > 0 for h in hs for p in h["probes"] for y in p["responses"])))
    for i, life in enumerate(main):
        a,b = dose[2*i:2*i+2]
        assert a["skip"] == 0 and b["skip"] == 8
        assert len(life["choices"]) == 36 and len(fuel[i]["choices"]) == 44
        assert life["initial"] == a["initial"] == b["initial"] == fuel[i]["initial"]
        assert life["history"] == fuel[i]["history"]
        for x,y in zip(life["history"][:4], a["history"][:4]):
            assert all(y[k] == v for k,v in x.items())
        for new in fuel[i]["choices"]:
            if new["name"] != "live":
                continue
            old, = [r for r in life["choices"] if all(r[k]==new[k] for k in ("bits","delay","n","name"))]
            assert old["flow"] == new["flow"]
            if old["at"] >= 0:
                assert old["at"] == new["at"] and old["first"] == new["first"]
    for name,lives,start,end,key in [
        ("four",main,4,12,"probes"), ("back",main,12,20,"probes"),
        ("twelve",dose[::2],12,28,"probes"), ("lateFour",dose[1::2],12,28,"probes"),
        ("subtracted",dose[::2],12,28,"subtract")]:
        summary["switches"][name] = [switch(l["history"][start:end],key) for l in lives]
    for name, lives in [("original",main),("extended",fuel)]:
        results = summary["contacts"][name] = {}
        for n in (4,8,12,16,20,"wait"):
            part = [r for l in lives for r in l["choices"] if r["n"]==n]
            if not part:
                continue
            results[n] = sub = {}
            for variant in sorted({r["name"] for r in part}):
                block=[r for r in part if r["name"]==variant]
                assert len(block)==24
                sub[variant] = contact(block)
            if name=="extended":
                sub["energy"] = [min(r["energy"] for r in part),max(r["energy"] for r in part)]
    (folder/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(summary["switches"], summary["contacts"])


def grow(folder):
    folder.mkdir(parents=True,exist_ok=False)
    (folder/"genome.json").write_bytes((ROOT/"kraken/results/retention-v2/genome.json").read_bytes())
    with ThreadPoolExecutor(3) as pool:
        for job in ("reverse","dose","fuel"):
            list(pool.map(lambda i: run(folder,job,i),range(3)))
    audit(folder)


if __name__=="__main__":
    grow(Path(sys.argv[1]).resolve())
