"""#839. Transfer a single learned question row in a fixed Seebug body."""
from copy import deepcopy
import json
from pathlib import Path
from time import perf_counter

from .bug_consequence import LAB, SEEDS, worker, world, targets, challenges, measure, check_restart


def assay(seed):
    states = {name: json.loads((LAB / f"{seed}-{name}.json").read_bytes())
              for name in ("ordinary", "reverse", "shuffled")}
    original = states["ordinary"]
    assert original["gene"]["association"]["cues"] == ["K", "M"]
    assert all(state["gene"] == original["gene"] for state in states.values())
    graft = states["graft"] = deepcopy(original)
    graft["reader"]["keys"][0] = deepcopy(states["reverse"]["reader"]["keys"][0])
    assert graft != original and graft["reader"]["keys"][1] == original["reader"]["keys"][1]
    streams = challenges(seed)
    held, scenes = {}, []
    for n in (8, 12):
        for shift in (0, .1):
            scene = world(seed, n)
            scene["food"] = [[x+shift,y] for x,y in scene["food"]]
            scenes.append(dict(n=n, shift=shift, scene=scene, K={}, M={}))
    for name, state in states.items():
        with worker(state) as call:
            held[name] = call(exam=[dict(stream=s, cues=list("KM")) for s in streams])
            for row in scenes:
                scene = row["scene"]
                base = call(arena=dict(scene, cue=None, arm="original"))["trace"]
                assert call(arena=dict(scene, cue=None))["trace"] == base
                for cue in "KM":
                    query = dict(scene, cue=cue)
                    reverse = name == "reverse" or (name == "graft" and cue == "K")
                    want = targets(scene["stream"], cue, reverse)[0]
                    arms = ("live",) if name != "graft" else (
                        "live", "memoryCut", "outputCut", "motorCut", "cross")
                    for arm in arms:
                        trace = call(arena=dict(query, arm=arm))["trace"]
                        if arm in ("memoryCut", "outputCut"):
                            assert trace == base
                        result = measure(trace, base, scene, want)
                        if name == "graft" and arm == "live" and cue == "K" and row["n"] == 8 and row["shift"]:
                            result["restart"] = check_restart(state, call, query, trace)
                        row[cue][name if arm == "live" else arm] = result
    for row in scenes:
        for cue, ref in zip("KM", ("reverse", "ordinary")):
            r = row[cue]
            r["matches"] = r["graft"]["digest"] == r[ref]["digest"]
    misses = {}
    for name, replies in held.items():
        misses[name] = [[i, cue] for i, s in enumerate(streams) for k, cue in enumerate("KM")
                        if replies[i][k] != targets(s, cue, name == "reverse" or
                                                    (name == "graft" and cue == "K"))[0]]
    agreement = [sum(a[k] == b[k] for a,b in zip(held["graft"],held[ref],strict=True))
                 for k,ref in enumerate(("reverse","ordinary"))]
    return dict(seed=seed, held_misses=misses, agreement=agreement, scenes=scenes)


def report(rows):
    for row in rows:
        print(row["seed"], row["agreement"], {k:len(v) for k,v in row["held_misses"].items()})
    for shift in (0, .1):
        for cue in "KM":
            group = [s[cue] for r in rows for s in r["scenes"] if s["shift"] == shift]
            print(shift, cue, {arm:sum(x[arm]["hit"] for x in group)
                               for arm in group[0] if arm != "matches"},
                  "trace", sum(x["matches"] for x in group),
                  "redirected", sum(x["graft"]["source"] != x["ordinary"]["source"] for x in group))


if __name__ == "__main__":
    start = perf_counter()
    rows = []
    for seed in SEEDS:
        rows.append(assay(seed))
        print("completed",seed,flush=True)
    report(rows)
    out = Path(__file__).with_name("contact_transfer_839.json")
    if out.exists():
        assert json.loads(out.read_bytes()) == rows
    else:
        with out.open("x", encoding="utf8") as f:
            json.dump(rows, f, allow_nan=False, separators=(",",":"))
            f.write("\n")
    print("seconds", round(perf_counter()-start,1))
