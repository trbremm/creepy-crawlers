"""Check delivered motor effects and count all exposures, independent of the model."""
from pathlib import Path
import gzip
import json
import sys
import math

root = Path(__file__).parent
scores = {}
for world, folder in (("strip","release"),("strain","load/strain"),("sham","load/sham")):
    rows = json.loads(gzip.decompress((root/folder/"lives.json.gz").read_bytes()))
    report = json.loads((root/folder/"results.json").read_bytes())
    assert len({(r["seed"],r["side"],r["mode"],r["initial"]) for r in rows})==len(rows)==48
    summary = scores[world] = {}
    for mode in ("RG","GR","plain"):
        group = [r for r in rows if r["mode"]==mode]
        assert len(group)==16
        summary[mode] = {}
        for r in group:
            assert len(r["practice"])==64
            for age,tests in r["probes"].items():
                for x,y in (tests[:2], tests[2:]):
                    assert x["live"]["prior"]==y["live"]["prior"]
                    assert x["live"]["launch"]==y["live"]["launch"]
                    assert x["trace"]["gate"]==y["trace"]["gate"]
                    assert x["live"]["gate"]["address"]!=y["live"]["gate"]["address"]
                for test in tests:
                    assert test["live"]==test["restore"]
                    assert test["live"]["gate"]==test["never"]["gate"]==test["always"]["gate"]
                    assert test["live"]==test["always" if test["live"]["reopen"] else "never"]
        for age in (0,32,64):
            stat = dict(interrupt_load=0,interrupt_safe=0,hurt=0,wrong_motor=0)
            end = 0.
            for r in group:
                danger = r["initial"] ^ int(age==64)
                for test in r["probes"][str(age)]:
                    e = test["live"]
                    load = world!="sham" and e["order"]==danger
                    stop = e["reopen"] is not None
                    assert e["launch"]["span"]==9 and stop==bool(e["gate"]["interrupt"])
                    first = e["delivered"]
                    assert first==e["allowed"]==math.copysign(1,e["launch"]["request"][0])
                    last = first
                    if stop:
                        u = e["reopen"]
                        assert u["allowed"]==u["delivered"]==math.copysign(1,u["request"][0])
                        last = u["delivered"]
                    tail = 9-e["release"]
                    hurt = tail if load and (last==first if world=="strip" else not stop) else 0
                    assert hurt==e["hurt"]
                    turn = -1 if load and world=="strip" else 1
                    motion = r["side"]*(first*e["release"]+last*turn*tail)
                    relief = .035*motion*(1-2*r["need"])
                    expected = .90 - relief + .09*stop + .045*hurt
                    assert abs(e["final"][r["need"]]-expected)<1e-10
                    stat["wrong_motor"] += int(first!=turn*last)
                    stat["interrupt_load" if load else "interrupt_safe"] += int(stop)
                    stat["hurt"] += hurt
                    end += expected
            assert abs(end/64-report[mode][str(age)]["live"]["remaining"])<=.00000050001
            summary[mode][str(age)] = stat
        for start in (0,32):
            seq = {}
            for flag in (True,False):
                hist = []
                for r in group:
                    target = r["initial"] ^ int(start==32)
                    selected = [e for e in r["practice"][start:start+32] if (e["order"]==target)==flag]
                    assert len(selected)==16
                    hist.append([int(e["reopen"] is not None) for e in selected])
                seq["A" if flag else "B"] = list(map(sum,zip(*hist)))
            summary[mode]["visits "+str(start)] = seq
    print(world,summary["RG"])
if "--save" in sys.argv:
    (root/"audit.json").write_text(json.dumps(scores,indent=2)+"\n",encoding="utf8")
else:
    assert scores == json.loads((root/"audit.json").read_bytes())
