"""Measure motion and meshless strain during a stroke on a dynamic spring plant."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from meshless_probe import estimate, rotation


TICKS = 100
DT = 0.05
CASES = ("free", "clamped", "jam", "release")
MASSES = (0.6, 1.0, 1.6)
SEEDS = (31, 47, 59)


def driver(t, sign):
    return sign * 0.2 * (np.clip((t - 5) / 5, 0, 1) - np.clip((t - 60) / 5, 0, 1))


def advance(displacement, velocity, inertia, u, pinned, step):
    x, y = displacement
    extension = np.array([x - u, y - x])
    forces = np.array([-3 * extension[0] + 1.5 * extension[1], -1.5 * extension[1]])
    forces -= 1.05 * velocity
    reaction = -forces * pinned
    velocity += step * (forces + reaction) / inertia
    velocity[pinned] = 0
    displacement += step * velocity
    return reaction


def simulate(case, mass, sign, substeps=5):
    """Two damped masses, a prescribed driver and unilateral experiment constraints."""
    displacement = np.zeros(2)
    velocity = np.zeros(2)
    inertia = np.array([mass, 0.8 * mass])
    trajectory = []
    step = DT / substeps
    for tick in range(TICKS):
        for sub in range(substeps):
            u = driver(tick + (sub + 1) / substeps, sign)
            pinned = np.array([case == "jam" or (case == "release" and tick < 35),
                               case == "clamped"])
            reaction = advance(displacement, velocity, inertia, u, pinned, step)
        trajectory.append(dict(driver=float(u), displacement=displacement.tolist(),
                               traction=[float(3 * (displacement[0] - u)),
                                         float(1.5 * (displacement[1] - displacement[0]))],
                               reaction=reaction.tolist()))
    return trajectory


class Sensors:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        local = self.rng.uniform([0, -0.4, 0], [1, 0.4, 0], (32, 3))
        self.raw = np.concatenate((local, local + [1, 0, 0]))
        self.ids = np.repeat((0, 1), len(local))
        self.basis = rotation(self.rng)
        self.cloud = self.raw @ self.basis.T
        self.markers = np.array([[0, -1, 0], [1, -1, 0], [1, -1, 0]], dtype=float)

    def read(self, tick, row, moving):
        u, (x, y) = row["driver"], row["displacement"]
        points = self.raw.copy()
        local_x = points[:, 0] - self.ids
        starts = np.array([u, x])
        extensions = np.array([x - u, y - x])
        points[:, 0] += starts[self.ids] + extensions[self.ids] * local_x
        m = self.markers.copy()
        m[-1, 0] += x
        frame = self.basis
        translation = np.zeros(3)
        if moving:
            angle = 0.35 * np.sin(tick / 13)
            c, s = np.cos(angle), np.sin(angle)
            frame = self.basis @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            translation = (0.18 * np.sin(tick / 17)) * self.basis[:, 0]

        def transform(raw, noisy=False):
            result = raw @ frame.T + translation
            if noisy:
                result += self.rng.normal(0, 5e-4, size=raw.shape)
            return result

        # Objectivity of the true strain under the observer motion is checked on
        # end-to-end length before adding measurement noise.
        axis = frame[:, 0]
        endpoints = np.array([[u, 0, 0], [1 + x, 0, 0], [2 + y, 0, 0]])
        clean = transform(endpoints)
        measured_length = np.diff(clean, axis=0) @ axis
        assert np.allclose(measured_length, 1 + extensions, atol=1e-12, rtol=0)
        tensor, rank, _, _ = estimate(self.cloud, transform(points, noisy=True), self.ids)
        assert np.all(rank == 2)
        initial_axis = self.basis[:, 0]
        axial = np.einsum("i,nij,j->n", initial_axis, tensor, initial_axis)
        strain = [float(np.median(axial[self.ids == i])) for i in range(2)]
        measured_markers = transform(m, noisy=True)
        measured_axis = measured_markers[1] - measured_markers[0]
        measured_axis /= np.linalg.norm(measured_axis)
        travel = float((measured_markers[2] - measured_markers[1]) @ measured_axis)
        target = ((1 + extensions)**2 - 1) / 2
        return dict(travel=travel, strain=strain,
                    travel_error=float(abs(travel - x)),
                    strain_error=float(max(abs(np.array(strain) - target))))


def evaluate(case, mass, sign, seed, moving, trace):
    sensor = Sensors(seed)
    readings = [sensor.read(t, row, moving) for t, row in enumerate(trace)]
    first_travel = next((t for t in range(5, 60) if sign * readings[t]["travel"] >= 0.08), None)
    first_load = next((t for t in range(5, 60) if abs(readings[t]["strain"][0]) >= 0.05), None)
    return dict(case=case, mass=mass, sign=sign, seed=seed, moving=moving,
                travel_tick=first_travel, load_tick=first_load,
                peak_load=max(abs(x["strain"][0]) for x in readings[5:60]),
                held_load=float(np.mean([abs(x["strain"][0]) for x in readings[50:60]])),
                max_motion_error=max(x["travel_error"] for x in readings),
                max_strain_error=max(x["strain_error"] for x in readings),
                readings=readings)


def main():
    rows, physical = [], []
    for case, mass, sign in product(CASES, MASSES, (-1, 1)):
        trace = simulate(case, mass, sign)
        fine = simulate(case, mass, sign, substeps=10)
        error = max(np.max(np.abs(np.array(a["displacement"]) - b["displacement"]))
                    for a, b in zip(trace, fine, strict=True))
        physical.append(dict(case=case, mass=mass, sign=sign, trace=trace, finer_error=float(error)))
        for seed, moving in product(SEEDS, (False, True)):
            rows.append(evaluate(case, mass, sign, seed, moving, trace))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"dynamic_patch_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(sensor=rows, physical=physical), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
