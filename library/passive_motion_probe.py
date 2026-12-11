"""Measure motor shortfall alongside passive forward-only crawler behavior."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

import reverse as rev

DECIDE = Path(__file__).resolve().parents[1] / "decide"
sys.path.insert(0, str(DECIDE))
from effort_body import Effort
from motion_shortfall_probe import motion_error


DT = rev.C.DT
BLOCK = round(0.5 / DT)
KINDS = ("wall", "pocket", "wedge", "tight")
BUGS = "ABC"
CHANNELS = ("push", "turn")


def episode(kind, name, seed):
    world, target = rev.scene(kind, np.random.default_rng(seed), 12)
    bug = rev.Bug(name, 12, world, seed + 100_000)
    cells = [Effort(2, "part", 1, part, np.random.default_rng(100 + part))
             for part in (1, 2, 3)]
    physics_step = bug.e.step
    info = None

    def measured_step(*args):
        nonlocal info
        result = physics_step(*args)
        info = result[-1]
        return result

    bug.e.step = measured_step
    ticks = []
    blocks = []
    pending = dict.fromkeys(CHANNELS, False)
    relief_run = dict.fromkeys(CHANNELS, 0)
    effort_total = slip_total = 0.0
    for tick in range(round(12 / DT)):
        _, eye, _ = bug.senses(target)
        steer = float(bug.step(eye, 1.0))
        senses = np.array([bug.vf, bug.om / 2])
        field = motion_error(np.array([1.0, steer]), senses).clip(-0.5, 0.5)
        scores = np.stack([cell.step(field).clip(min=0) for cell in cells])
        effort_total += float(info["effort"]) * DT
        slip_total += float(info["slip"]) * DT
        ticks.append([bug.vf, bug.om, steer, float(info["effort"]), float(info["slip"]),
                      bool(bug.e.touch.any()), *scores.ravel().tolist()])
        elapsed = tick + 1
        if elapsed % BLOCK == 0:
            samples = np.array(ticks[-BLOCK:])
            vf, yaw, steer_mean, effort, slip = samples[:, :5].mean(axis=0)
            directed = yaw * np.sign(steer_mean)
            contact = bool(samples[:, 5].any())
            stalls = [contact and vf < 0.25,
                      contact and abs(steer_mean) >= 0.60 and directed < 0.12]
            relief = [vf >= 0.5, abs(steer_mean) >= 0.30 and directed >= 0.24]
            outputs = samples[:, 6:].mean(axis=0).reshape(3, 2)
            row = dict(time_s=round(elapsed * DT, 6), speed=float(vf), yaw=float(yaw),
                       steer=float(steer_mean), effort=float(effort), slip=float(slip),
                       contact=contact, cell_scores=outputs.tolist(), channels={})
            for i, channel in enumerate(CHANNELS):
                stall = bool(stalls[i])
                clears = False
                if elapsed > 2 * BLOCK:
                    if stall:
                        pending[channel] = True
                        relief_run[channel] = 0
                    elif pending[channel]:
                        relief_run[channel] = relief_run[channel] + 1 if relief[i] else 0
                        if relief_run[channel] == 2:
                            clears = True
                            pending[channel] = False
                score = float(outputs[:, i].mean())
                row["channels"][channel] = dict(
                    stall=stall, clear=bool(relief[i] and not contact), clears=clears,
                    score=score, alarm=score >= 0.15)
            blocks.append(row)
        eaten = bool(np.linalg.norm(target - bug.head()) < rev.BG.EAT)
        if eaten:
            break

    return dict(kind=kind, bug=name, world_seed=seed, reached_food=eaten,
                elapsed_s=round(elapsed * DT, 6), leg_effort_integral=effort_total,
                slip_integral=slip_total, blocks=blocks)


@torch.no_grad()
def main():
    if (rev.BEND, rev.BS.FOLLOW, rev.BS.LEGS) != ("leaky", "follow_chain_avg_s3", 0):
        raise SystemExit("Use BEND=leaky FOLLOW=follow_chain_avg_s3 LEGS=0")
    rows = []
    for k, kind in enumerate(KINDS):
        for b, i in product(range(len(BUGS)), range(6)):
            rows.append(episode(kind, BUGS[b], 1_387_600 + 10_000 * k + 100 * b + i))
        print(f"{kind}: {len(rows)}/72 worlds", flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(rev.OUT) / f"passive_motion_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(rows, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
