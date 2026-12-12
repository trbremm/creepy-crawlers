"""First assembly screen: follow a moving neighbour with the frozen flight board."""
import json
from pathlib import Path

import numpy as np

import fly


START = np.array([0.16, 0.25, 0.20])
DURATION = 0.40


def neighbour(time, side):
    return START + np.array([0.08 + 0.06 * time, side * 0.06, 0.0])


def trial(seed, side, enabled):
    body = fly.FL.Fly(START, seed)
    board = fly.make("part", seed, m=1.0)
    peak_z_error = 0.0
    peak_tilt = 0.0
    samples = []
    for tick in range(round(DURATION / fly.DT)):
        if tick % fly.SUB == 0:
            if not enabled:
                board.eh[:] = 0  # Silence the outgoing horizontal eye port before its consumers read it.
            command = board(body, neighbour(body.t, side))
        body.step(command)
        tilt = np.degrees(np.arccos(np.clip(body.Rm[2, 2], -1, 1)))
        peak_tilt = max(peak_tilt, float(tilt))
        peak_z_error = max(peak_z_error, abs(float(body.p[2] - START[2])))
        if (tick + 1) % 40 == 0:
            samples.append(dict(time=body.t, follower=body.p.tolist(), leader=neighbour(body.t, side).tolist(),
                                sensed_bearing=board.eh.tolist(), turn=board.trace["turn"]))
    return dict(seed=seed, side=side, enabled=enabled, samples=samples,
                toward_cm=100 * side * (body.p[1] - START[1]),
                distance_cm=100 * np.linalg.norm(body.p - neighbour(body.t, side)),
                max_altitude_error_cm=100 * peak_z_error, max_tilt_deg=peak_tilt)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    trials = [trial(seed, side, enabled) for seed in (1, 2, 3)
              for side in (-1, 1) for enabled in (False, True)]
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(trials, output, indent=2, allow_nan=False)
    for neutral, active in zip(trials[::2], trials[1::2]):
        print(f"seed {active['seed']} side {active['side']:+d} "
              f"toward {active['toward_cm']:.2f} cm, gap active/neutral "
              f"{active['distance_cm']:.2f}/{neutral['distance_cm']:.2f} cm, "
              f"peak altitude error {active['max_altitude_error_cm']:.2f} cm")
