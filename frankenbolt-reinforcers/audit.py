"""Independent check of bodies, matched schedules, first choices and total costs."""
import gzip
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).parent/"result"
lives = json.loads(gzip.decompress((root/"lives.json.gz").read_bytes()))
scores = json.loads((root/"results.json").read_bytes())
assert len(lives)==24
for seed in (903,906,913,916):
    twins = [r["training"] for r in lives if r["course"]["seed"]==seed]
    assert len(twins)==6 and all(len(row)==288 for row in twins)
    assert all(row[0]["request"]==twins[0][0]["request"] for row in twins)
    for events in zip(*twins):
        assert len({(e["booth"],e["signal"],e["full"],e["kind"]) for e in events})==1
    for row in twins:
        for i in (0,144):
            for kind in ("useful","sham","steady"):
                cases = [e for e in row[i:i+144] if e["kind"]==kind]
                assert len(cases)==48
                assert sum(e["signal"] for e in cases)==(0 if kind=="steady" else 24)
                assert sum(bool(e["signal"])!=e["full"] for e in cases)==(24 if kind=="sham" else 48)

for r in lives:
    for e in r["training"]:
        assert e["inspect"]==int(e["request"]>0)
        assert e["cue"]==e["inspect"]*e["signal"]
        go = int(bool(e["delivered"]))
        assert go==1-e["stop_request"]
        final = [x+.025*e["inspect"]+.08*go for x in e["start"]]
        final[r["course"]["target"]] -= .52*go*e["full"]
        assert max(abs(x-y) for x,y in zip(final,e["rested"]))<1e-10
        e["cost"] = sum(x*x for x in final)

print("arm | inspections useful/sham/steady by quarter | total cost | final useful minus sham by seed")
for arm in scores:
    rows = [r["training"] for r in lives if r["course"]["arm"]==arm]
    assert len(rows)==4
    counts = []
    for i in range(0,288,72):
        block = []
        for kind in ("useful","sham","steady"):
            events = [e for row in rows for e in row[i:i+72] if e["kind"]==kind]
            n = sum(e["inspect"] for e in events)
            s = scores[arm][str(i)][kind]
            assert n==s["inspect"] and s["n"]==len(events)==96
            assert abs(mean(e["cost"] for e in events)-s["cost"])<.000001
            block.append(n)
        counts.append(block)
    diff = [sum(e["inspect"]*((e["kind"]=="useful")-(e["kind"]=="sham"))
                for e in row[-72:]) for row in rows]
    print(arm, counts, round(mean(e["cost"] for row in rows for e in row),6), diff)
