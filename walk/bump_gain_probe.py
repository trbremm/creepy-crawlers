"""Calibrate small-signal steering gain on free steps and measure transfer to bumps."""

from datetime import datetime, timezone
from itertools import product
import json
from statistics import median

import numpy as np

from reflex_seam_probe import HERE, obstacle, record
from soft_dodge_probe import outcome


CONTROLLERS = (1, 2, 3)
ARMS = ("fixed", "pooled", "grip")
REFERENCE = 0.25


def pulse_pair(controller, start, onset, base, phase_shift, magnitude, gain=None):
    rows = []
    for sign in (-1, 1):
        def pulse(tick, current_gain):
            if not onset <= tick < onset + 10:
                return 0.0
            return sign * magnitude * (1 if gain is None else current_gain)

        rows.append(record(controller, None, start, seed_base=base, phase_shift=phase_shift,
                           steer_gain=gain, steer_pulse=pulse)["ticks"])
    negative, positive = rows
    assert negative[:onset] == positive[:onset]
    assert negative[onset]["grip"] == positive[onset]["grip"]
    headings = [row[onset + 14]["heading"] - row[onset - 1]["heading"] for row in rows]
    response = (headings[1] - headings[0]) / (2 * magnitude)
    return dict(controller=controller, body_seed=base + start, onset=onset,
                grip=positive[onset]["grip"], yaw_deltas=headings, response=response)


def fit(rows):
    slopes = [r["response"] for r in rows]
    center = median(slopes) if slopes else None
    enough = len(slopes) >= 6 and center > 0.20
    gain = float(np.clip(REFERENCE / center, 0.25, 0.75)) if enough else 0.5
    return dict(samples=len(slopes), median=center, gain=gain, fallback=not enough)


def calibrate(rows, left_out):
    train = [row for row in rows if row["controller"] != left_out]
    return dict(pooled=fit(train),
                lower=fit([row for row in train if row["grip"] < 0.5]),
                loaded=fit([row for row in train if row["grip"] >= 0.5]))


def reading(fit_data, arm):
    def gain(grip):
        if arm == "fixed":
            return 0.5
        key = "pooled" if arm == "pooled" else ("loaded" if grip >= 0.5 else "lower")
        return fit_data[key]["gain"]
    return gain


def main():
    if obstacle.FEEL != "ray":
        raise SystemExit("Use FEEL=ray for the frozen leg controller")
    calibration = [
        pulse_pair(c, s, t, 1_390_400, 0, 0.10)
        for c, s, t in product(CONTROLLERS, range(4), (40, 55, 70, 85, 100, 115))
    ]
    gains = {controller: calibrate(calibration, controller) for controller in CONTROLLERS}
    print("Gains fitted on open ground and frozen", flush=True)

    held_out = [
        dict(arm=arm, **pulse_pair(c, s, t, 1_390_500, np.pi / 4, 0.20, reading(gains[c], arm)))
        for c, s, t, arm in product(CONTROLLERS, range(4), (47, 77, 107), ARMS)
    ]
    print(f"Finished {len(held_out)} held-out open pulse pairs", flush=True)

    bumps = []
    for c, angle, s in product(CONTROLLERS, (-50, -25, 25, 50, None), range(4)):
        runs = {}
        for arm in ("baseline", *ARMS):
            runs[arm] = record(c, angle, s, seed_base=1_390_600, phase_shift=np.pi / 4,
                               dodge="baseline" if arm == "baseline" else "half",
                               steer_gain=reading(gains[c], arm) if arm != "baseline" else None)
        summary = outcome(runs)
        until = (summary["first"] + 31) if summary["first"] is not None else None
        summary["bias_abs_sum"] = {arm: sum(abs(t["steer_bias"]) for t in run["ticks"][:until])
                                   for arm, run in runs.items()}
        bumps.append(dict(controller=c, angle=angle, body_seed=1_390_600 + s, **summary))

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"soft_bump_gain_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(reference=REFERENCE, calibration=calibration, frozen_gains=gains,
                       held_out=held_out, bumps=bumps),
                  file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
