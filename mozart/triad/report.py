"""Count paired effects by site, never treating overlapping sites as independent."""
from pathlib import Path
import gzip
import json
from statistics import median


def qualifies(v):
    a,c,m = map(abs,v)
    return a>=1e-5 and m>=.2*a and c<.1*a


def report(path):
    d = json.loads(gzip.decompress(Path(path).read_bytes()))
    pairs = d["records"]
    assert d["restart"] and d["attempts"]==0 and len(pairs)==28
    assert all((p["c"],p["a"]) in {(r["a"],r["c"]) for r in pairs} for p in pairs)
    print("pairs",len(pairs),"triples",sum(len(p["bs"]) for p in pairs))
    print("different signs",sum(p["arms"]["same"]["sign"]!=p["arms"]["opposite"]["sign"] for p in pairs))
    for arm in pairs[0]["arms"]:
        rows = [p["arms"][arm] for p in pairs]
        print(arm,"flips range",min(r["count"] for r in rows),max(r["count"] for r in rows),
              "peak residual",max(r["load"] for r in rows))
    for mode in pairs[0]["arms"]["same"]["tests"]:
        valid = []
        print(mode)
        for arm in pairs[0]["arms"]:
            tests = [p["arms"][arm]["tests"][mode] for p in pairs]
            both = [list(v) for t in tests for v in zip(*(s["local"] for s in t))]
            assert len(both)==sum(len(p["bs"]) for p in pairs)
            effects = [abs(m) for v in both for a,c,m in v]
            print(arm, "median A",median(abs(a) for v in both for a,c,m in v),
                  "max interaction",max(effects), "nonzero",sum(m>1e-10 for m in effects),
                  "field >1e-10",sum(s["field"]>1e-10 for t in tests for s in t),
                  "pass by time", [sum(qualifies(v[i]) for v in both) for i in [0,1]])
            valid.append([v[0][2] if all(map(qualifies,v)) and v[0][2]*v[1][2]>0 else 0 for v in both])
            if mode in ("fixed","still"):
                assert max(effects)<1e-10
        print("stable by arm", [sum(bool(x) for x in v) for v in valid])
        print("learned",sum(a*b<0 and not c and not d for a,b,c,d in zip(*valid)))


def transplant(path):
    p = next(p for p in json.loads(gzip.decompress(Path(path).read_bytes()))["records"]
             if (p["a"],p["c"])==(24,98))
    data = json.loads(Path(path).with_name("swap.json").read_text())
    for k in ("same","opposite"):
        assert data[k]==p["arms"][k]["tests"]["reverse"][1]["local"][p["bs"].index(21)]
    assert abs(data["fixed"][2])<1e-10
    single = Path(path).with_name("single.json")
    if single.exists():
        rows = json.loads(single.read_text())
        assert data["changed"]==[92,98]
        assert {(r["matched"],r["site"]) for r in rows}=={(m,k) for m in (True,False) for k in (92,98)}
        assert max(abs(r["local"][2]) for r in rows)<1e-10
    print({k:v for k,v in data.items() if k!="variants"})
    for matched in (True,False):
        vs = [r["local"] for r in data["variants"] if r["matched"]==matched]
        assert len(vs)==16
        print("closer to matched",matched,"pass",sum(map(qualifies,vs)),
              "median interaction",median(v[2] for v in vs))


if __name__=="__main__":
    import sys
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("probes.json.gz")
    report(path)
    if path.with_name("swap.json").exists():
        transplant(path)
