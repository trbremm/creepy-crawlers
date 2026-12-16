"""Audit recorded motor choices without loading the learner."""
import json
import gzip
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
MODES = ("old", "protect", "discount", "uniform", "local", "shift")
ARMS = ("wake", "rest", "replay", "prune", "both")


def load():
    groups = []
    for seed in range(5201,5233):
        group = json.loads(gzip.decompress((HERE/f"result/{seed}.json.gz").read_bytes()))
        assert [r["mode"] for r in group] == list(MODES)
        for r in group:
            assert r["seed"] == seed and r["before"] == group[0]["before"]
            assert r["event"] == group[0]["event"]
            for a in ARMS:
                f = r["forks"][a]
                assert f["expired"]["ttl"] == 0
                x,y = [f[k]["events"] for k in ("lasting","accident")]
                assert len(x)==len(y)==16 and x[0]["request"] == y[0]["request"]
                assert all(u["blocked"]==v["blocked"] for u,v in zip(x,y))
                for u,v in zip(x,y):
                    assert u["push"] == (1.65 if u["j"]==0 and u["side"]==r["good"]
                                         else -.1 if u["side"]==r["good"] else .1)
                    assert v["push"] == (-.1 if v["side"]==r["good"] else .1)
        groups.extend(group)
    return groups


def metrics(rows, arm):
    def score(r):
        g = r["good"]
        f = r["forks"][arm]
        def ok(t, danger=True):
            return ((t["target"] != g) == danger and t["trained"] == g and t["new"] == g)
        l, a = f["lasting"], f["accident"]
        first = f["first"]
        return dict(avoid=first["target"]!=g, trained=first["trained"]==g, new=first["new"]==g,
                    joint=ok(first), retained=first["present"], expired=ok(f["expired"]),
                    lasting=ok(l["end"]), accident=ok(a["end"],False),
                    both=ok(l["end"]) and ok(a["end"],False),
                    accidentTurn=a["end"]["target"]==g, lastingTurn=l["end"]["target"]!=g,
                    retry=any(e["side"]==g and e["j"]==0 for e in a["events"]),
                    liveAvoid=l["events"][0]["side"]!=g,
                    upkeep=first["upkeep"], strainL=mean(e["strain"] for e in l["events"]),
                    strainA=mean(e["strain"] for e in a["events"]))
    scored = [score(r) for r in rows]
    return {k:sum(v) if type(v[0]) is bool else round(mean(v),4)
            for k in scored[0] for v in [[s[k] for s in scored]]}


if __name__ == "__main__":
    data = load()
    base = data[::6]
    print("Shock exposures",sum(r["event"]["push"]==1.65 for r in base))
    print("Before", [sum(r["before"][k]==r["good"] for r in base) for k in ("target","trained","new")])
    result = {}
    for mode in MODES:
        rows = [r for r in data if r["mode"]==mode]
        result[mode] = {a:metrics(rows,a) for a in ARMS}
        print(mode, result[mode]["both"])
    for a in ARMS:
        print(a,result["local"][a])
    (HERE/"summary.json").write_text(json.dumps(result, indent=2)+"\n")
