"""Read the two pulse windows after simulation, independent of motor decisions."""
import json
import math
from pathlib import Path
import sys
from .brownian_read import read


def measure(folder, name):
    full = read(folder / f"{name}.json.gz")
    controls = read(folder / f"{name}-control.json.gz")
    live = full["live"]["rows"]
    cut = controls["cut"]["rows"]
    assert len(live) == len(cut) == 300
    assert controls["checkpoint"]["rows"] == live[:40]
    assert all(r["attempts"] == 0 for r in
               (full["live"], controls["cut"], controls["checkpoint"]))
    assert all(r["familiar"] == 0 for r in cut)
    angle = [math.degrees(math.remainder(a["heading"]-b["heading"], math.tau))
             for a, b in zip(live, cut)]
    for axis, end in zip("xy", (39, 179)):
        window = range(end-19, end+121)
        peak = max(window, key=lambda i: abs(angle[i]))
        slow = min(window, key=lambda i: live[i]["speed"])
        def jump(i):
            return abs(math.degrees(math.remainder(
                live[i]["heading"]-live[i-1]["heading"], math.tau)))
        turn = max(window, key=jump)
        yield dict(name=name, axis=axis, cloud=full["genome"]["founder"]["cloud"],
                   peak=peak, lag=peak-end, degrees=angle[peak], end=angle[end],
                   extra=abs(angle[peak])-abs(angle[end]), final=angle[end+120],
                   slow=slow, speed=live[slow]["speed"], turn=turn, jump=jump(turn))


def report(folder):
    panel = [json.loads(s) for s in (folder / "panel.jsonl").read_text().splitlines()]
    assert [r["name"] for r in panel] == ["stock", *map(str, range(1801, 1921))]
    assert all(r["exact_restart"] and r["exact_repeat"] for r in panel)
    rows = [item for r in panel for item in measure(folder, r["name"])]
    for axis in "xy":
        stock, *cases = [r for r in rows if r["axis"] == axis]
        print(axis, "stock", stock)
        print("late, late adding >=1 degree, peak below 1 degree",
              sum(r["lag"] > 0 for r in cases),
              sum(r["lag"] > 0 and r["extra"] >= 1 for r in cases),
              sum(abs(r["degrees"]) < 1 for r in cases))
        for key, fn in [("jump", max), ("speed", min), ("extra", max), ("lag", max)]:
            print(key, fn(cases, key=lambda r: r[key]))
    for x, y in zip(rows[2::2], rows[3::2], strict=True):
        if (x["lag"] > 0) != (y["lag"] > 0):
            print("changed timing", x["name"], x["lag"], y["lag"])
    return rows


if __name__ == "__main__":
    report(Path(sys.argv[1]))
