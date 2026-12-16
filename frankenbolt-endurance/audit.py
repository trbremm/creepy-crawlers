"""Frozen trace audit. No live controller imports or precomputed scores."""
from pathlib import Path
import json
import gzip
import sys
import math
import statistics

here = Path(__file__).parent
rows = json.loads(gzip.decompress((here/"study/lives.json.gz").read_bytes()))
assert len(rows)==32
out = {}
for variety in (False,True):
    group = [r for r in rows if r["course"]["variety"]==variety]
    report = out["change" if variety else "same"] = {}
    for age in ("0","96"):
        for rep in (False,True):
            audit = report[age+("-repeat" if rep else "-fresh")] = {}
            exposures, holds, cliff, flips, waiting, prior = [],[],[],[],[],[]
            benefit = []
            for r in group:
                c = r["course"]
                j = c["target"]
                tests = {(t["cue"],t["level"]):t for t in r["probes"][age] if t["repeated"]==rep}
                assert len(tests)==9
                for (cue,level),test in tests.items():
                    assert test["long"]==test["restore"]
                    for arm in ("near","half","long","boredom","stay","stop","trace","empty"):
                        e = test[arm]
                        assert e["before"]==test["long"]["before"]
                        assert e["bored"]==test["long"]["bored"]
                        assert e["intent"]==test["long"]["intent"]
                        assert e["delivered"]==e["allowed"]
                        continuing = bool(e["delivered"])
                        if arm not in ("stop","stay"):
                            assert continuing != bool(e["stop_request"])
                        if continuing:
                            assert e["delivered"]==math.copysign(1,e["intent"][0])==c["side"]*(1-2*j)
                        expected = [x+(.16 if continuing and cue!=2 else 0) for x in e["before"]]
                        assert all(abs(a-b)<1e-10 for a,b in zip(expected,e["immediate"]))
                        if continuing and cue==c["useful"]:
                            expected[j] = max(0.,expected[j]-.52)
                        assert all(abs(a-b)<1e-10 for a,b in zip(expected,e["final"]))
                    if cue<2:
                        a,b = (sum(x*x for x in test[k]["final"]) for k in ("stop","stay"))
                        benefit.append((min(a,b),sum(x*x for x in test["long"]["final"])))
                good = c["useful"]
                def go(cue,level,arm="long"):
                    return bool(tests[cue,level][arm]["delivered"])
                exposures.append(tests[good,0]["long"]["bored"])
                holds.append(go(good,0) and not go(good,0,"near") and not go(good,2) and not go(1-good,0))
                cliff.append(go(good,0) and not go(good,0,"near"))
                flips.append(go(good,1,"boredom") and not go(good,1))
                waiting.extend(go(2,l,"boredom") and not go(2,l) for l in range(3))
                prior.append(tests[good,0]["long"]["after"])
            audit.update(matched_four=sum(holds),late_reversal=sum(cliff),
                         boredom_stopped_moderate=sum(flips),boredom_stopped_idle=sum(waiting),
                         response_loss=statistics.mean(exposures),after_urgent=statistics.mean(prior),
                         best_possible=statistics.mean(x[0] for x in benefit),
                         physical=statistics.mean(x[1] for x in benefit))
            assert abs(audit["physical"]-json.loads((here/"study/results.json").read_bytes())[
                "change" if variety else "same"][age]["repeated" if rep else "fresh"]["long"]["physical"])<.00000051
    print(variety,report["96-repeat"])
if "--save" in sys.argv:
    (here/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
else:
    assert out==json.loads((here/"audit.json").read_bytes())
