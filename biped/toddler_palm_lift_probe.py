"""Use the supported toddler to test one planned palm lift and return."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, points
from spatial_body import SpatialBody
from toddler_four_support_probe import lowest_point
from toddler_kneel_probe import SIDE_GROUPS, allocation, floor_contacts, kneel_pose, register
from toddler_stance_probe import DURATION, SAMPLE_INTERVAL, SEEDS, initial_velocity, posture_servo


PARAMETERS = (65, 10, 129, (-8, -8), 45)
TUNING_SEED = 101
ROLLS = (0, 9, 17)
LIFTS = (12, 24, 40)


def ramp(time, start, end):
    fraction = float(np.clip((time - start) / (end - start), 0, 1))
    return fraction * fraction * (3 - 2 * fraction)


def trial(body, support_map, seed, reflected, roll, lift, shoulder=0, coordinated=False, export=False):
    model, data = body.model, body.data
    assert kneel_pose(body, PARAMETERS)
    contacts, extra = floor_contacts(body, support_map)
    assert not extra and all(contacts.values())
    preload = allocation(body, contacts)["vertical"]["torque_nm"]
    baseline = body.angles()
    targets = baseline.copy()
    moving = "right" if reflected else "left"
    moving_palm = f"{moving}_palm"
    moving_elbow = f"{moving}_elbow"
    moving_shoulder = f"{moving}_shoulder_pitch"
    shift_sign = -1 if reflected else 1
    other_supports = [group for group in SIDE_GROUPS if group != moving_palm]
    pelvis = data.body("pelvis")
    height = float(data.qpos[2])
    start_up = pelvis.xmat.reshape(3, 3)[:, 2].copy()
    gravity = abs(model.opt.gravity[2])
    weight = float(model.body_mass.sum() * gravity)
    duration_scale = np.sqrt(model.qpos0[2] / gravity)
    data.qvel[:] = initial_velocity(body, seed, reflected)
    start_com_y = float(data.subtree_com[pelvis.id, 1])
    sample_ticks = round(SAMPLE_INTERVAL / model.opt.timestep)
    final_tick = round(DURATION / model.opt.timestep)
    frames = []
    force = np.zeros(6)
    for tick in range(final_tick + 1):
        time = tick * model.opt.timestep
        if coordinated:
            shift = ramp(time, .45, 1.06) - ramp(time, 1.13, 1.52)
            moving_phase = ramp(time, .85, 1.10) - ramp(time, 1.40, 1.74)
        else:
            shift = ramp(time, .45, 1.15) - ramp(time, 2.05, 2.55)
            moving_phase = ramp(time, .95, 1.45) - ramp(time, 1.73, 2.20)
        targets["spine_lower_roll"] = baseline["spine_lower_roll"] + np.deg2rad(roll * shift_sign * shift)
        targets["spine_upper_roll"] = baseline["spine_upper_roll"] + np.deg2rad(roll * shift_sign * shift)
        targets[moving_elbow] = baseline[moving_elbow] + np.deg2rad(lift * moving_phase)
        targets[moving_shoulder] = baseline[moving_shoulder] + np.deg2rad(shoulder * moving_phase)
        posture_servo(body, duration_scale, targets, preload)

        if tick % sample_ticks == 0:
            mujoco.mj_forward(model, data)
            contacts, extra = floor_contacts(body, support_map)
            support = dict.fromkeys(SIDE_GROUPS, 0.)
            for group, patches in contacts.items():
                for index, _, _, _ in patches:
                    mujoco.mj_contactForce(model, data, index, force)
                    support[group] += float(force[0] / weight)
            up = pelvis.xmat.reshape(3, 3)[:, 2]
            frame = {
                "t": round(time, 3),
                "support": {name: round(value, 5) for name, value in support.items()},
                "extra_floor_contacts": extra,
                "palm_clearance": lowest_point(body, body.hands[moving]),
                "com_shift_to_support_m": float(-shift_sign * (data.subtree_com[pelvis.id, 1] - start_com_y)),
                "drop": float(height - data.qpos[2]),
                "tilt_change": float(np.arccos(np.clip(up @ start_up, -1, 1))),
            }
            if export:
                landmarks = points(body)
                frame["points"] = [np.round(landmarks[name], 5).tolist() for name in POINTS]
            frames.append(frame)
        if tick < final_tick:
            body.step()

    consecutive = longest = 0
    for frame in frames:
        released = (frame["palm_clearance"] >= .003 and frame["support"][moving_palm] <= .01
                    and all(frame["support"][part] > .01 for part in other_supports)
                    and not frame["extra_floor_contacts"])
        consecutive = consecutive + 1 if released else 0
        longest = max(consecutive, longest)
    release_duration = max(0, longest - 1) * SAMPLE_INTERVAL
    returned = np.mean([min(frame["support"].values()) > .01 for frame in frames if frame["t"] >= 2.7])
    max_drop = max(frame["drop"] for frame in frames)
    max_tilt = max(frame["tilt_change"] for frame in frames)
    extra_free = not any(frame["extra_floor_contacts"] for frame in frames)
    return {
        "seed": seed, "moving": moving, "roll_degrees_per_spine": roll, "elbow_degrees": lift,
        "shoulder_degrees": shoulder, "coordinated": coordinated,
        "release_duration": round(release_duration, 3),
        "peak_clearance_m": max(frame["palm_clearance"] for frame in frames),
        "peak_shift_m": max(frame["com_shift_to_support_m"] for frame in frames),
        "returned_fraction": float(returned), "max_drop": max_drop, "max_tilt": max_tilt,
        "extra_free": extra_free,
        "passed": bool(release_duration >= .16 and returned >= .8 and extra_free
                       and max_drop <= .08 and max_tilt <= .45),
        "frames": frames if export else None,
    }


def score(result):
    return (result["passed"], result["extra_free"], result["release_duration"],
            result["returned_fraction"], result["peak_clearance_m"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--coordinated", action="store_true", help="use a shorter shift and a shoulder pulse")
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    body = SpatialBody(morphology="toddler")
    support_map = register(body)
    if args.coordinated:
        grid = product((9, 13, 17), (24,), (8, 16, 24))
    else:
        grid = product(ROLLS, LIFTS, (0,))
    tuning = [trial(body, support_map, TUNING_SEED, False, *settings, coordinated=args.coordinated)
              for settings in grid]
    best = max((candidate for candidate in tuning if candidate["roll_degrees_per_spine"]), key=score)
    roll, lift, shoulder = (best["roll_degrees_per_spine"], best["elbow_degrees"], best["shoulder_degrees"])
    control = (roll, lift, 0) if args.coordinated else (0, lift, 0)
    configurations = (control, (roll, lift, shoulder))
    trials = [trial(body, support_map, seed, reflected, *settings, coordinated=args.coordinated, export=True)
              for settings, seed, reflected in product(configurations, SEEDS, (False, True))]
    for result in tuning + trials:
        print({name: value for name, value in result.items() if name != "frames"})
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"points": POINTS, "tuning": tuning, "tested": trials},
                  file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
