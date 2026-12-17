"""Post hoc controls: fixed bisection and blindly applying the previous fix."""
from .bench import generate, lane, probe
from .score import audit, assess, MODES


def bisect(c, first):
    lo, hi = 1, 10
    stages = []
    while lo <= hi:
        if lo == hi and (hi == 10 or hi+1 in stages):
            break  # position inferred, output lane visible
        mid = first if not stages else (lo+hi+1)//2
        stages.append(mid)
        data = probe(c, mid)
        if data["observed"][0] != data["expected"][0]:
            hi = mid-1
        elif data["observed"][1] == data["expected"][1]:
            lo = mid+1
        else:
            break
    return stages


def controls():
    cases = generate()
    _, rows = audit()
    stale = []
    for c in cases.values():
        old = c["previous"]
        stale.append(assess(c, [], [old,lane(c,old)], "stale"))
    print("Old patch, terminal only:", sum(s["masked"] for s in stale))
    for mode in MODES:
        group = [r for r in rows if r["mode"] == mode]
        costs = []
        same = []
        for r in group:
            case = cases[r["case"]]
            first = (5,5,6)[r["reader"]-1]  # most common unaided opening
            path = bisect(case, first)
            stats = assess(case, [probe(case,i) for i in path], r["truth"], mode)
            assert stats["visible"]
            same.append(path == r["stages"])
            costs.append(len(path))
        print(mode, "observed",sum(r["inspections"] for r in group),
              "bisection",sum(costs),"same path",sum(same))
    for mode in ("aligned", "stale"):
        diffs = []
        for name in cases:
            cost = {r["mode"]:r["inspections"] for r in rows if r["case"] == name}
            diffs.append(cost[mode] - cost["none"])
        print(mode, "cheaper/tied/costlier", sum(d<0 for d in diffs),diffs.count(0),sum(d>0 for d in diffs))


if __name__ == "__main__":
    controls()
