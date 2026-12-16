"""Measure confirmation from local motion in a prescribed meshless spring bench."""

from datetime import datetime, timezone
from itertools import product
import json

import numpy as np

from reflex_beat_probe import HERE, VOLUMES, Reflex, exact_clock, measure, phase_clock, schedule
from reflex_confirmation_probe import ConfirmationHold
from meshless_probe import estimate, rotation


COUNTS = (32, 64, 128)
SEEDS = (31, 47, 59)
STATES = ("free", "clamped", "blocked")
NUISANCES = ("quiet", "base", "neighbor", "both")
ARMS = ("oracle", "world", "ambient_strain", "local_strain", "local_motion")
LATENCY = 3
RELIEF_DELAY = 7


def observation(count, seed, sign, state, nuisance):
    rng = np.random.default_rng(seed)
    q = rotation(rng)
    patch = rng.uniform([0, -0.4, 0], [1, 0.4, 0], (count, 3))
    rest = np.concatenate((patch, patch + [0, 0, 0.05]))
    ids = np.repeat((0, 1), count)
    stroke = sign * 0.2 if state != "blocked" else 0
    middle = stroke / 3 if state == "clamped" else stroke
    moved = rest.copy()
    moved[:count, 0] += stroke + (middle - stroke) * patch[:, 0]
    if nuisance in ("neighbor", "both"):
        moved[count:, 0] -= sign * 0.20

    initial_basis = q
    global_offset = np.zeros(3)
    current_basis = q
    if nuisance in ("base", "both"):
        theta = 0.35
        turn = np.array([[np.cos(theta), -np.sin(theta), 0],
                         [np.sin(theta), np.cos(theta), 0], [0, 0, 1]])
        current_basis = q @ turn
        global_offset = (sign * 0.18) * q[:, 0]
    # Markers are attached to the actuator base, with one marker on the slider.
    # Their differential remains observable when the entire mount moves.
    markers = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 0]], dtype=float)
    advanced = markers.copy()
    advanced[-1, 0] = stroke

    def observed(points, basis, offset):
        return points @ basis.T + offset + rng.normal(0, 5e-4, size=points.shape)

    def coordinates(m):
        axis = m[1] - m[0]
        axis /= np.linalg.norm(axis)
        return float((m[-1] - m[0]) @ axis), axis

    before = observed(markers, initial_basis, np.zeros(3))
    after = observed(advanced, current_basis, global_offset)
    prior_local, prior_axis = coordinates(before)
    current_local, _ = coordinates(after)
    values = dict(world=float(sign * ((after[-1] - before[-1]) @ prior_axis)),
                  local_motion=float(sign * (current_local - prior_local)))
    cloud = rest @ initial_basis.T
    current = observed(moved, current_basis, global_offset)
    fit_leak = {}
    for key, membership in (("ambient_strain", None), ("local_strain", ids)):
        tensor, _, _, neighbors = estimate(cloud, current, membership)
        axial = np.einsum("i,nij,j->n", initial_basis[:, 0], tensor[:count], initial_basis[:, 0])
        values[key] = float(abs(np.median(axial)))
        fit_leak[key] = int((ids[neighbors[:count]] != 0).sum())
    accepted = {k: v >= (0.04 if k.endswith("strain") else 0.10) for k, v in values.items()}
    accepted["oracle"] = state != "blocked"
    return dict(count=count, seed=seed, sign=sign, state=state, nuisance=nuisance,
                scores=values, cross_neighbors=fit_leak, accepted=accepted)


class MechanicalHold(ConfirmationHold):
    def __init__(self, clock, enabled, observations, arm, terminal):
        super().__init__(clock, enabled, LATENCY, False, False)
        self.observations = observations
        self.arm = arm
        self.terminal = terminal

    def result_at(self, tick, action):
        # The plant decides what happened, then publishes only the sensor's readout.
        condition = self.terminal if self.enabled[tick] else "blocked"
        sensed = self.observations[(1 if action > 0 else -1, condition)]
        return sensed["accepted"][self.arm]


def run_loop(spec, clock, lookup, arm, terminal, blocked, sign):
    stimuli, enabled = schedule(4, sign, False, blocked)
    hold = MechanicalHold(clock, enabled, lookup, arm, terminal)
    trace = Reflex(spec, "relief_switch", RELIEF_DELAY).run(stimuli, enabled, hold=hold)
    return dict(**measure(trace, sign), trace=trace, reports=hold.reports, holds=hold.events)


def main():
    spec = json.loads((VOLUMES / "reflex_graph.json").read_text())
    clock = phase_clock(exact_clock(5, 0), exact_clock(6, 2))
    sensory, closed = [], []
    for count, seed, nuisance in product(COUNTS, SEEDS, NUISANCES):
        lookup = {}
        for sign, state in product((-1, 1), STATES):
            row = observation(count, seed, sign, state, nuisance)
            lookup[(sign, state)] = row
            sensory.append(row)
        for terminal, blocked, sign in product(("free", "clamped"), (False, True), (-1, 1)):
            for arm in ARMS:
                closed.append(dict(count=count, seed=seed, nuisance=nuisance, terminal=terminal,
                                   blocked=blocked, sign=sign, arm=arm,
                                   **run_loop(spec, clock, lookup, arm, terminal, blocked, sign)))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = HERE / "results" / f"mechanical_confirmation_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(sensory=sensory, reflex=closed), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
