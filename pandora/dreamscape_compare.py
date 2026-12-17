"""Compare complete offline audits. Never copy individual state into the report."""
import json
from pathlib import Path
import sys
from .dreamscape_audit import summarize


def load(path):
    return json.loads(path.read_bytes())


def compare(level, terrain):
    old, new = summarize(level), summarize(terrain)
    if old != load(Path(__file__).with_name("dreamscape_health.json")):
        raise ValueError("Level audit changed")
    result = dict(seed=171217, levelAuditMatches=True, terrainAudit=new, profiles={})
    for name, root in (("level", level), ("terrain", terrain)):
        standard = root/"standard-1"
        profile = dict(dusk=load(standard/"dusk.json"), corners=load(standard/"corners.json")[0],
                       compact=load(root/"compact.json"))
        for group in ("standard", "growing"):
            rooms = [load(root/(group+"-1")/f"round-{i}.json") for i in range(1,7)]
            profile[group] = {}
            for guest in rooms[0]:
                rows = [r[guest] for r in rooms]
                profile[group][guest] = {key: [r[key] for r in rows] for key in
                    ("stalled","cells","distance","forecast","arrival","eaten") if key in rows[0]}
                if group == "growing":
                    compact = profile["compact"][guest]
                    assert compact["samples"] == 1080 and all(compact["changedRooms"].values())
                    assert all(r["pending"]+r["history"] == 180*i-1
                               for i,r in enumerate(compact["rests"],1))
                    assert all(any(v.values()) for k,v in compact["probes"].items()
                               if k.endswith(".summary"))
        lumen = load(standard/"latest.json")["lumen"]["memory"]
        sites = list(lumen["inquiry"]["sites"].values())
        assert all(c["count"][0] == c["count"][1] for c in sites)
        profile["pairedAtEnd"] = sum(c["count"][1] for c in sites)
        assert profile["pairedAtEnd"] == 1080
        for trial in profile["dusk"]:
            assert trial["matched"]["control"]["changed"] == 0
            assert trial["matched"]["levelZ"]["sitesChanged"] == (name == "terrain")
        assert profile["dusk"][0]["free"]["intact"]["stalled"] == profile["standard"]["lumen"]["stalled"][-1]
        result["profiles"][name] = profile
    for guest in ("pillbug8","pillbug32","kraken-plain","kraken-mirrored"):
        assert old["standard"][guest] == new["standard"][guest]
    return result


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
