"""Independent accounting of schedule, maintenance, intervention and held-out choices."""
import gzip
import json
from pathlib import Path
from statistics import mean

here = Path(__file__).parent
root = here/"result"
def read(name):
    return json.loads(gzip.decompress((root/(name+".json.gz")).read_bytes()))
train,forks = read("training"),read("forks")
assert len(train)==128 and len(forks)==160
adults = {r["seed"]:r for r in train if r["mode"]=="adaptive"}
assert len(adults)==32


def check(events,load=3.,heat=0.):
    for e in events:
        heat = .9*heat+.01*e["upkeep"]
        load = .25*load+2.25+e.get("push",0.)
        assert abs(heat-e["heat"])<1e-10
        assert abs(max(0.,abs(load)-2.4/(1+heat))-e["strain"])<1e-10
        if "side" in e:
            assert e["side"]==int(e["request"]>0)
            assert abs(e["push"])==(.025 if e["j"]<2 else .55)
    return load,heat

for r in train:
    assert len(r["events"])==160
    check(r["events"])
    for z in range(2):
        chunk = r["events"][80*z:80*z+80]
        assert [sum(e["j"]==j and e["zone"]==z for e in chunk) for j in range(8)]==[23,23,8,8,8,8,1,1]
        assert not any(e["known"] for e in chunk if e["j"]>=6)
for r in forks:
    a = adults[r["seed"]]
    assert a["probe"]==r["before"]
    assert len(r["interval"])==len(r["after"])==32
    check(r["interval"]+r["after"],*check(a["events"]))
    if r["arm"]!="wake":
        assert not any("side" in e for e in r["interval"])
        n = r["before"]["contacts"]
        assert r["probe"]["contacts"]==n-(n//4 if r["arm"] in ("prune","both") else 0)
    assert not any(e.get("j",0)>=6 for e in r["interval"])


def avg(xs):
    return round(mean(xs),6)


def measure(rows):
    assert len(rows)==32
    records = [e for r in rows for e in r["probe"]["records"]]
    def tests(z):
        return [e for e in records if e["zone"]==z and e["j"]==6]
    rare = tests(0)+tests(1)
    events = [e for r in rows for e in (r["after"] if "after" in r else r["events"])]
    result = dict(correct=[sum(e["excess"]==0 for e in tests(z)) for z in range(3)],
                  left=sum(e["n"] for e in rare),
                  unavoidable_left=sum(e["n"] for e in records if e["j"]==7 and e["zone"]<2),
                  errors=[avg(e["error"] for e in tests(z)) for z in range(3)],
                  expense=avg(r["probe"]["expense"] for r in rows),
                  strain=avg(e["strain"] for e in events))
    result["common_contacts"] = sum(e["n"] for e in records if e["zone"]<2 and e["j"]<2)
    result["old_by_polarity"] = [sum(e["excess"]==0 for r in rows if r["seed"]%2==polarity
                               for e in r["probe"]["records"] if e["zone"]==0 and e["j"]==6)
                               for polarity in (0,1)]
    if "after" in rows[0]:
        passive = {r["seed"]:r for r in forks if r["arm"]=="rest"}
        result["better_than_rest"] = sum(mean(e["strain"] for e in r["after"]) <
            mean(e["strain"] for e in passive[r["seed"]]["after"]) for r in rows)
        result["removed"] = sum(r["before"]["contacts"]-r["probe"]["contacts"] for r in rows)
        result["live_first"] = sum(e["push"]<0 for r in rows for e in r["after"][:8] if e["j"]==6)
    else:
        result["credit"] = [avg(v for e in records if e["j"] in js and e["zone"]<2 for v in e["credit"])
                            for js in ((6,),(7,),(0,1))]
        result["blocked_minus_open"] = [
            round(mean(e["push"] for e in events if e["j"] in js and e["known"] and e["blocked"])
                  -mean(e["push"] for e in events if e["j"] in js and e["known"] and not e["blocked"]),6)
            for js in ((2,4),(3,5),(0,1))]
    return result

out = {}
for key,rows in (("mode",train),("arm",forks)):
    for arm in sorted({r[key] for r in rows}):
        out[arm] = measure([r for r in rows if r[key]==arm])
        print(arm,out[arm])
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")
