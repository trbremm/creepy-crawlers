"""Read-only aggregate audit for a local Yin window. Never export raw frames."""
import json
import math
import statistics
import sys
from pathlib import Path
from sphero.curious_t1 import GAIN


def audit(path):
    with Path(path).open(encoding="utf-8") as stream:
        frames = [r for r in map(json.loads, stream) if r["event"] == "frame"]
    origin = frames[0]["host_t"]
    live = [r for r in frames if r["mode"] == "open"]
    crossing = next(i for i, r in enumerate(live) if r["motor"] > 10)
    def speed(r):
        return 100 * math.hypot(*r["sample"]["velocity"])
    peak = max(live[crossing:], key=speed)
    def window(anchor, start, end):
        group = [r for r in live if start <= r["host_t"] - anchor["host_t"] < end]
        turns = [abs((a["angle"] - b["angle"] + 180) % 360 - 180)
                 for a, b in zip(group, group[1:])]
        return dict(n=len(group), median_intent=round(statistics.median(
            r["intent"]["speed"] * GAIN for r in group), 2),
            median_motor=statistics.median(r["motor"] for r in group),
            max_motor=max(r["motor"] for r in group),
            median_cm_s=round(statistics.median(map(speed, group)), 2),
            first_heading=group[0]["angle"], last_heading=group[-1]["angle"],
            largest_step=max(turns), thumps=sum(r["intent"]["thump"]["hit"] for r in group),
            collisions=sum(e["event"] == "collision_detected" for r in group for e in r["events"]))
    return dict(crossing_s=round(live[crossing]["host_t"]-origin, 2),
                before_crossing=window(live[crossing], -2, 0),
                after_crossing=window(live[crossing], 0, 2),
                peak_s=round(peak["host_t"]-origin, 2), peak_cm_s=round(speed(peak), 2),
                peak_motor=peak["motor"], peak_heading=peak["angle"],
                before=window(peak, -3.5, -1.5), burst=window(peak, 0, 2),
                later=window(peak, 3.5, 5.5), followup=window(peak, 10, 15))


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), indent=2))
