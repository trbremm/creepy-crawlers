"""Probe leaky relay-ring joins, expression inhibition, and delayed local credit."""

import argparse
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from latch import Ring, lib


RELAYS = ("relay_avg_s2", "relay_avg_s3", "relay_dens_norm_s1")
LENGTHS = (4, 8, 16)
DENSITIES = (0.5, 1, 2, 3)
SEEDS = (31, 47, 59)
RETURNS = {"open": 0.0, "even": 0.65, "half": -0.65}
STRUCTURAL_CASES = ("silent", "drive", "brake", "negative", "a", "b", "sum")
CREDIT_CASES = ("negative", "expected", "positive", "blocked", "withheld")
PAYOFFS = torch.tensor([-0.50, 0.25, 1.00, 1.00, 1.00])


class Board:
    """Two independent relay strips, each with a leaky field join."""

    def __init__(self, part, length, density, seed, batch, return_gain):
        self.rings = [Ring(part, length, density, seed + channel, batch)
                      for channel in range(2)]
        self.return_gain = return_gain

    def step(self, stimulus):
        arrows = []
        for channel, ring in enumerate(self.rings):
            join = stimulus[:, channel] + self.return_gain * ring.last()
            arrows.append(ring.step(join.clamp(-1, 1)).mean(dim=1))
        return torch.stack(arrows, dim=1)


def structural(part, length, density, seed, topology):
    lap = length + 1
    stop = 5 * lap
    rows = len(STRUCTURAL_CASES)
    stimulus = torch.zeros(10 * lap, rows, 2, 2)
    for assigned in range(2):
        stimulus[2 * lap:stop, 1:3, assigned, assigned] = 0.70
        stimulus[2 * lap:stop, 3, assigned, assigned] = -0.70
        stimulus[2 * lap:4 * lap, 4, assigned, assigned] = 0.45
        stimulus[2 * lap + lap // 2:4 * lap + lap // 2, 5, assigned, assigned] = -0.30
    stimulus[:, 6] = stimulus[:, 4] + stimulus[:, 5]

    board = Board(part, length, density, seed, rows * 2, RETURNS[topology])
    trace = torch.stack([board.step(tick.reshape(-1, 2)).reshape(rows, 2, 2)
                         for tick in stimulus])
    expressed = trace.clone()
    expressed[stop:stop + lap, 2] *= 0.15
    results = []
    for assigned in range(2):
        x = trace[:, :, assigned, assigned]
        y = expressed[:, :, assigned, assigned]
        latent = x - x[:, :1]
        early = slice(stop, stop + lap)
        rebound = slice(stop + lap, stop + 2 * lap)
        late = slice(stop + 4 * lap, stop + 5 * lap)
        drives = [float(latent[i * lap:(i + 1) * lap, 1].mean()) for i in (2, 4)]
        interference = latent[:, 6] - latent[:, 4] - latent[:, 5]
        results.append(dict(
            assigned=assigned, buildup=drives[1] - drives[0],
            post_trace=float(latent[rebound, 2].mean()),
            post_expression=float((y[rebound, 2] - x[rebound, 0]).mean()),
            late_trace=float(latent[late, 2].mean()),
            negative_trace=float(latent[rebound, 3].mean()),
            latent_difference=float((x[:, 1] - x[:, 2]).abs().max()),
            suppression=float(1 - y[early, 2].norm() / y[early, 1].norm())
            if y[early, 1].norm() > 0 else None,
            interference_rms=float(interference[2 * lap:].square().mean().sqrt()),
            trace=x[:, 1].tolist(),
        ))
    return results


def structural_checks(row, open_row):
    return dict(
        buildup=row["buildup"] >= 0.08,
        rebound=row["post_trace"] >= 0.12 and row["post_expression"] >= 0.12,
        exceeds_open=row["post_expression"] - open_row["post_expression"] >= 0.08,
        fades=abs(row["late_trace"]) < 0.75 * abs(row["post_trace"]),
        brake=(row["suppression"] or 0) >= 0.80 and row["latent_difference"] == 0,
        polarity=row["negative_trace"] <= -0.12,
        superposition=row["interference_rms"] <= 0.10,
    )


def credit(part, length, density, seed):
    lap = length + 1
    rows = len(CREDIT_CASES)
    board = Board(part, length, density, seed, 2 * rows, RETURNS["even"])
    silent = torch.zeros(2 * rows, 2)
    one_channel = torch.eye(2).repeat(rows, 1)
    for _ in range(2 * lap):
        board.step(silent)
    for _ in range(3 * lap):
        latent = board.step(0.7 * one_channel)
    strongest, chosen = latent.max(dim=1)
    executed = strongest > 0.12
    executed[2 * CREDIT_CASES.index("withheld"):] = False
    eligibility = torch.nn.functional.one_hot(chosen, 2).float() * executed[:, None]
    for _ in range(lap):
        board.step(silent)
        eligibility *= 2 ** (-1 / lap)
    surprise = (PAYOFFS - 0.25).repeat_interleave(2)
    surprise[2 * CREDIT_CASES.index("blocked"):2 * CREDIT_CASES.index("withheld")] = 0
    gain = 1 + torch.tanh(surprise[:, None] * eligibility)
    for _ in range(3 * lap):
        board.step(silent)
    response = torch.stack([board.step(0.4 * gain) for _ in range(2 * lap)])
    response = response[-lap:].mean(dim=0).reshape(rows, 2, 2)
    delta = response - response[CREDIT_CASES.index("expected")]

    results = []
    for assigned in range(2):
        selected = delta[:, assigned, assigned]
        other = delta[:, assigned, 1 - assigned]
        actions = [int(chosen[i]) if executed[i] else None for i in range(assigned, 2 * rows, 2)]
        checks = dict(
            action=actions == [assigned, assigned, assigned, assigned, None],
            signs=bool(selected[0] <= -0.03 and selected[2] >= 0.03),
            untaken=bool(other.abs().max() <= 1e-6),
            blocked=bool(selected[3].abs() <= 1e-6),
            withheld=bool(selected[4].abs() <= 1e-6),
        )
        results.append(dict(assigned=assigned, actions=dict(zip(CREDIT_CASES, actions)),
                            eligibility=eligibility.reshape(rows, 2, 2)[:, assigned].tolist(),
                            response=response[:, assigned].tolist(),
                            selected_delta=selected.tolist(), other_delta=other.tolist(),
                            checks=checks))
    return results


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("structural", "credit"))
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"compulsion_{args.stage}_{stamp}.json"
    rows = []
    for name in RELAYS:
        part = lib.load(name)
        for length, density, seed in product(LENGTHS, DENSITIES, SEEDS):
            common = dict(relay=name, length=length, density=density, seed=seed)
            if args.stage == "credit":
                rows.extend(dict(**common, **row) for row in credit(part, length, density, seed))
                continue
            open_rows = structural(part, length, density, seed, "open")
            for topology in RETURNS:
                tested = open_rows if topology == "open" else structural(part, length, density, seed, topology)
                for row, control in zip(tested, open_rows):
                    rows.append(dict(**common, topology=topology, **row,
                                     checks=structural_checks(row, control)))
        print(name, flush=True)
    with destination.open("x", encoding="utf-8") as file:
        json.dump(rows, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")
    print(destination, flush=True)


if __name__ == "__main__":
    main()
