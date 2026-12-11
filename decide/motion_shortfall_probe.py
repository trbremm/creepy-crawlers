"""Probe the local expected-motion shortfall using the frozen effort cell."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from effort_body import Effort


CASES = {
    "rest": ((0, 0), (0, 0)),
    "forward_stall": ((0.75, 0), (0, 0)),
    "reverse_stall": ((-0.75, 0), (0, 0)),
    "following": ((0.75, 0), (0.75, 0)),
    "wrong_way": ((0.75, 0), (-0.75, 0)),
    "split_a": ((0.5, 0.5), (0, 1)),
    "balanced": ((0.5, 0.5), (0.5, 0.5)),
    "split_b": ((0.5, 0.5), (1, 0)),
}
DURATIONS = {31: 48, 47: 64, 59: 80}
ACTIVE = {"forward_stall": 0, "reverse_stall": 0, "wrong_way": 0,
          "split_a": 0, "split_b": 1}


def motion_error(command, speed):
    return 0.5 * (np.abs(command) - np.sign(command) * speed)


def trial(kind, part, density, seed):
    names = list(CASES)
    pairs = np.array(list(CASES.values()))
    command, sensed = pairs[:, 0], pairs[:, 1]
    drive = DURATIONS[seed]
    steps = 40 + drive + 80
    cell = Effort(len(names) * 3, kind, density, part, np.random.default_rng(seed))
    inputs = np.zeros((steps, len(names), 2))
    error = motion_error(command, sensed)
    inputs[40:40 + drive] = error
    traces = []
    for local in inputs:
        pooled = local.mean(axis=1, keepdims=True)
        fields = np.concatenate((local, pooled), axis=1).clip(-0.5, 0.5)
        traces.append(cell.step(fields.ravel()).reshape(len(names), 3).clip(min=0))
    traces = np.array(traces)
    steady = traces[40 + drive - 12:40 + drive].mean(axis=0)
    recovered = traces[-12:].mean(axis=0)
    effort = np.square(command).sum(axis=1) * (drive + 80)
    rows = {}
    for i, name in enumerate(names):
        active = ACTIVE.get(name)
        channels = steady[i, :2]
        if active is None:
            local_ok = channels.max() <= 0.08
        else:
            local_ok = channels[active] >= 0.15 and channels[1 - active] <= 0.08
        rows[name] = dict(
            steady=steady[i].tolist(), recovered=recovered[i].tolist(),
            output_integral=traces[:, i].sum(axis=0).tolist(),
            effort_proxy=float(effort[i]), trace=traces[:, i].round(6).tolist(),
            checks=dict(local=bool(local_ok), recovered=bool(recovered[i, :2].max() <= 0.08),
                        pooled_cancels=bool(steady[i, 2] <= 0.08) if name.startswith("split") else None),
        )
    assert rows["split_a"]["effort_proxy"] == rows["balanced"]["effort_proxy"] == rows["split_b"]["effort_proxy"]
    return dict(kind=kind, part=part, density=density, seed=seed, drive_ticks=drive, cases=rows)


def main():
    torch.set_num_threads(1)
    variants = [("hand", None, 1, seed) for seed in DURATIONS]
    variants.extend(("part", part, density, seed)
                    for part, density, seed in product((1, 2, 3), (0.5, 1, 2, 3), DURATIONS))
    rows = [trial(*variant) for variant in variants]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"motion_shortfall_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(rows, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
