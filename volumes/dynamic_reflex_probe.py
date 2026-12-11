"""Close a travel-confirmation latch around a two-spring dynamic plant."""

from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

import numpy as np

from dynamic_patch_probe import CASES, MASSES, SEEDS, DT, advance
from engine import Compiler, Runner
from meshless_probe import rotation


HERE = Path(__file__).resolve().parent
WINDOWS = ((5, 100), (110, 205))
LOAD_LIMIT = 48
STRIDE = 5


def measure(displacement, drive, tick, moving, basis, rng):
    """Observe proximal travel and actuator-side axial strain from local markers."""
    x = float(displacement[0])
    markers = np.array([[0, -1, 0], [1, -1, 0], [1 + x, -1, 0],
                        [drive, 0, 0], [1 + x, 0, 0]], dtype=float)
    frame, offset = basis, np.zeros(3)
    if moving:
        c, s = np.cos(0.35 * np.sin(tick / 13)), np.sin(0.35 * np.sin(tick / 13))
        frame = basis @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        offset = (0.18 * np.sin(tick / 17)) * basis[:, 0]
    observed = markers @ frame.T + offset + rng.normal(0, 5e-4, size=markers.shape)
    axis = observed[1] - observed[0]
    axis /= np.linalg.norm(axis)
    travel = (observed[2] - observed[1]) @ axis
    extension = (observed[4] - observed[3]) @ axis
    return float(travel), float((extension**2 - 1) / 2)


def compile_buffer():
    descriptor = json.loads((HERE / "examples" / "reflex_history_buffer.json").read_text())
    program = Compiler(descriptor).build()
    return program, {k: v[0] for k, v in program["inputs"].items()}


def episode(program, slots, case, mass, sign, seed, moving, arm):
    rng = np.random.default_rng(seed)
    basis = rotation(rng)
    displacement, velocity = np.zeros(2), np.zeros(2)
    inertia = np.array([mass, 0.8 * mass])
    drive = 0.0
    trace, requests = [], []
    for index, (start, stop) in enumerate(WINDOWS):
        # Let the actuator and plant settle between requests.
        start_window = 0 if index == 0 else WINDOWS[index - 1][1]
        buffer = Runner.from_program(program)
        direction = sign * (-1 if index else 1)
        bouts, exposure = [], 0
        completed = failure = False
        first = stopped = None
        enabled_before = False
        for tick in range(start_window, stop):
            travel, load = measure(displacement, drive, tick, moving, basis, rng)
            if tick == start:
                buffer = Runner.from_program(program)
            row = buffer.step((
                (slots["capture"], True),
                (slots["load"], Fraction(round(load * 10**6), 10**6)),
                (slots["travel"], Fraction(round(direction * travel * 10**6), 10**6)),
            ))
            recent = tick >= start and any(Fraction(v) >= Fraction(8, 100) for v in row[12:])
            if recent and not completed:
                completed = True
                first = tick
            if enabled_before and abs(Fraction(row[0])) >= Fraction(5, 100):
                exposure += 1
                if exposure >= LOAD_LIMIT:
                    failure = True
                    stopped = tick
            enabled = tick >= start and not failure and not (completed if arm == "latched" else recent)
            if enabled and not enabled_before:
                bouts.append(tick)
            target = direction * 0.2 if enabled else 0.0
            pinned = np.array([case == "jam" or (case == "release" and tick < 35),
                               case == "clamped"])
            for _ in range(STRIDE):
                drive += float(np.clip(target - drive, -0.04 / STRIDE, 0.04 / STRIDE))
                advance(displacement, velocity, inertia, drive, pinned, DT / STRIDE)
            trace.append(dict(tick=tick, travel=travel, load=load, drive=drive, enabled=enabled,
                              recent=recent, completed=completed, exposure=exposure, failed=failure))
            enabled_before = enabled
        requests.append(dict(start=start, first_completion=first, load_stop=stopped, bouts=bouts))
    return dict(case=case, mass=mass, sign=sign, seed=seed, moving=moving, arm=arm,
                requests=requests, trace=trace)


def main():
    program, slots = compile_buffer()
    rows = [episode(program, slots, *case) for case in product(
        CASES, MASSES, (-1, 1), SEEDS, (False, True), ("rolling", "latched"))]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = HERE / "results" / f"dynamic_reflex_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(rows, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
