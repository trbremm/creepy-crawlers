"""Apply the nested history and completion latch to one proximal tentacle bend."""

from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np

from tentacle import Tentacle, mujoco


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "volumes"))
from engine import Compiler, Runner


WINDOWS = ((10, 140), (165, 295))
DT = 0.02
ARMS = ("rolling", "latched")
SIZES = (8, 12, 16)
SEEDS = (411, 419, 431, 443)


def quantize(x):
    return Fraction(round(float(x) * 10**6), 10**6)


def episode(program, slots, fixture, n, seed, sign, arm):
    rng = np.random.default_rng(seed)
    wall_distance = 0.080 + rng.uniform(-0.004, 0.004)
    wall = -sign * wall_distance if fixture == "wall" else None
    plant = Tentacle(n, floor=False, ceiling=False, wall=wall)
    plant.reset(rng.normal(0, 0.003, size=n))
    cmd = np.zeros(n)
    trace, requests = [], []
    for index, (start, stop) in enumerate(WINDOWS):
        beginning = 0 if index == 0 else WINDOWS[index - 1][1]
        direction = sign if index == 0 else -sign
        buffer = Runner.from_program(program)
        reference = float(plant.d.qpos[0])
        completed = failed = before = False
        first = stopped = None
        exposure = powered = 0
        bouts = []
        peak_motion = peak_contact = 0.0
        for tick in range(beginning, stop):
            angle = float(plant.d.qpos[0])
            if tick == start:
                buffer = Runner.from_program(program)
                reference = angle
            travel = direction * (angle - reference)
            load = float(plant.touch().sum())
            row = buffer.step(((slots["capture"], True), (slots["load"], quantize(load)),
                               (slots["travel"], quantize(travel))))
            recent = tick >= start and any(Fraction(v) >= Fraction(1, 5) for v in row[12:])
            if recent and not completed:
                completed = True
                first = tick
            if before and Fraction(row[0]) > 1:
                exposure += 1
                if exposure >= 18:
                    failed = True
                    stopped = tick
            enabled = tick >= start and not failed and not (completed if arm == "latched" else recent)
            if enabled and not before:
                bouts.append(tick)
            powered += int(enabled)
            if tick >= start:
                peak_motion = max(peak_motion, travel)
                peak_contact = max(peak_contact, load)
            if tick % 2 == 0:
                trace.append(dict(tick=tick, points=plant.points().round(5).tolist(), travel=round(travel, 5),
                                  contact=round(load, 5), enabled=enabled, recent=recent,
                                  completed=completed, failed=failed))
            cmd[0] = 0.4 * direction if enabled else 0
            plant.step(cmd, k=10)
            before = enabled
        requests.append(dict(start=start, completed=first, load_stop=stopped, bouts=bouts,
                             powered_ticks=powered, peak_motion=peak_motion, peak_contact=peak_contact))
    return dict(fixture=fixture, n=n, seed=seed, sign=sign, arm=arm, wall=wall,
                requests=requests, trace=trace)


def main():
    path = HERE.parent / "volumes" / "examples" / "reflex_history_buffer.json"
    program = Compiler(json.loads(path.read_text(encoding="utf-8"))).build()
    slots = {k: v[0] for k, v in program["inputs"].items()}
    rows = [episode(program, slots, *case) for case in product(
        ("clear", "wall"), SIZES, SEEDS, (-1, 1), ARMS)]
    path = HERE / "results" / f"tentacle_completion_{datetime.now(timezone.utc):%Y%m%dT%H%M%S%f}Z.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(version=mujoco.__version__, control_tick_s=DT, sample_stride=2, rows=rows),
                  file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


if __name__ == "__main__":
    main()
