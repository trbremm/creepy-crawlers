"""Feed a local bump trace into the existing steer input, with and without a seam."""

from datetime import datetime, timezone
from itertools import product
import json

import numpy as np

from reflex_seam_probe import HERE, TICKS, record


ARMS = ("baseline", "plain", "half")
AFTER = 30


def outcome(runs):
    ticks = runs["baseline"]["ticks"]
    first = next((i for i, t in enumerate(ticks) if t["contact_depth"] > 0), None)
    if first is None:
        assert all(t["steer_bias"] == 0 for row in runs.values() for t in row["ticks"])
        return dict(first=None, yaw=None)
    for row in runs.values():
        assert row["ticks"][:first + 1] == ticks[:first + 1]
    if first + AFTER >= TICKS or abs(ticks[first]["inward_lateral"]) < 1e-6:
        return dict(first=first, yaw=None)
    side = -np.sign(ticks[first]["inward_lateral"])
    yaw = {}
    displacement = {}
    for arm, row in runs.items():
        start, end = row["ticks"][first], row["ticks"][first + AFTER]
        yaw[arm] = float(side * (end["heading"] - start["heading"]))
        dx, dy = np.array(end["position"]) - start["position"]
        displacement[arm] = float(side * (-np.sin(start["heading"]) * dx + np.cos(start["heading"]) * dy))
    return dict(first=first, yaw=yaw, displacement=displacement)


def main():
    rows = []
    for variant, angle, phase in product((1, 2, 3), (-55, -30, 30, 55, None), range(4)):
        runs = {arm: record(variant, angle, phase, seed_base=1_390_100, dodge=arm) for arm in ARMS}
        summary = outcome(runs)
        for arm, row in runs.items():
            ticks = row["ticks"]
            summary.setdefault("total_abs_bias", {})[arm] = sum(abs(t["steer_bias"]) for t in ticks)
            trace = np.zeros(2)
            matching, count = 0, 0
            for i, t in enumerate(ticks):
                heading = ticks[i - 1]["heading"] if i else 0.0
                tangent = np.array([-np.sin(heading), np.cos(heading)])
                lateral = float(trace @ tangent)
                if abs(lateral) >= 0.01 and arm != "baseline":
                    count += 1
                    matching += (t["steer_bias"] * lateral < 0)
                c, s = np.cos(heading), np.sin(heading)
                touch = np.array(t["arrows"]["touch"]) * 4
                trace = 0.85 * trace + 0.15 * (touch @ np.array([[c, s], [-s, c]]))
            summary.setdefault("away_bias", {})[arm] = [matching, count]
        rows.append(dict(variant=variant, angle=angle, phase_offset_index=phase,
                         summary=summary, runs=runs))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"soft_dodge_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(rows, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
