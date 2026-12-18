"""Read-only scoring after training. Export measurements without animal state."""
import json
from pathlib import Path
import sys
from .hive_school import FIXED, SEEDS, put


def compare(rows, arms, offsets):
    out = {}
    if len(rows) != len(arms)*len(SEEDS)*len(offsets):
        raise ValueError("Unexpected number of assessments")
    for arm in arms:
        tests = [r for r in rows if r["arm"] == arm]
        if {(r["seed"],tuple(r["offset"])) for r in tests} != {(s,o) for s in SEEDS for o in offsets}:
            raise ValueError("Incomplete paired evaluation")
        out[arm] = dict(places=sum(t["centre"]["places"] for t in tests),
                        stalls=sum(t["centre"]["stalls"] for t in tests),
                        effort=sum(t["centre"]["effort"] for t in tests),
                        escapes=sum(t["corner"]["first"] is not None for t in tests),
                        attempts=len(tests))
    return out


def report(folder):
    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())
    schools, scores, forks, rebuilt, transfer = map(read, ("schools","scores","forks","rebuild","transfer"))
    if len(schools) != 2*len(SEEDS) or len(forks) != len(SEEDS) or len(rebuilt) != len(SEEDS):
        raise ValueError("Incomplete schools")
    for s in schools:
        schedule = [r["mask"] for r in s["lessons"]]
        if s["arm"] == "fixed" and tuple(schedule) != FIXED:
            raise ValueError("Unexpected fixed school")
        if len(schedule) != 6 or schedule[0] != 0 or schedule[-1] != 7:
            raise ValueError("Unexpected school length or boundary")
        if any(r["choice"]["next"] != r["mask"] or not r["replayed"] for r in s["lessons"]):
            raise ValueError("Schedule or rest mismatch")
    arms = ["hive","fixed","newborn","passive"]
    familiar = compare([r for r in scores if not any(r["offset"])],arms,[(0,0)])
    unseen = compare([r for r in scores if any(r["offset"])],arms,[(.027,-.019),(-.041,.033)])
    extra = compare(transfer,["practice","centre","hive","newborn","passive"],[(.014,.038),(-.023,-.047)])
    return dict(familiar=familiar, unseen=unseen, followup=extra,
                schools=schools, forks=forks, rebuilt=rebuilt, scores=scores, transfer=transfer)


if __name__ == "__main__":
    data = report(Path(sys.argv[1]))
    for key in ("familiar","unseen","followup"):
        print(key, data[key])
    # Each public row is one measurement or decision record. No saved tissues.
    exposure = json.loads((Path(sys.argv[1])/"exposure.json").read_bytes())
    check = Path("frankenbolt-aurora/exposure.json")
    if json.loads(check.read_bytes()) != exposure:
        raise ValueError("Changed exposure results")
    public = Path("frankenbolt-aurora/school.json")
    if public.exists():
        if json.loads(public.read_bytes()) != data:
            raise ValueError("Different school evidence")
    else:
        put(public, "{\n"+",\n".join(
            json.dumps(k)+": "+("[\n"+",\n".join(map(json.dumps,v))+"\n]" if isinstance(v,list)
                                else json.dumps(v)) for k,v in data.items())+"\n}\n")
