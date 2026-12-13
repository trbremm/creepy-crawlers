"""Reposition the future tripod palm while the opposite palm can support load."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, points
from spatial_body import SpatialBody
from toddler_four_support_probe import lowest_point
from toddler_kneel_probe import floor_contacts, kneel_pose, register
from toddler_palm_lift_probe import PARAMETERS, ramp
from toddler_stance_probe import DURATION, SAMPLE_INTERVAL, SEEDS, initial_velocity, posture_servo
from toddler_tripod_probe import mirrored_pose, mirrored_torques, tripod_candidate


CONTROLS = ("direct", "staged", "low_friction")


def four_preload(body, contacts):
    """Solve vertical balance with equal-load preference where it is redundant."""
    model, data = body.model, body.data
    centers, jacobians = [], []
    for patches in contacts.values():
        locations, derivatives = [], []
        for index, geom, _, _ in patches:
            location = data.contact[index].pos.copy()
            location[2] = 0
            jacobian = np.zeros((3, model.nv))
            mujoco.mj_jac(model, data, jacobian, None, location, int(model.geom_bodyid[geom]))
            locations.append(location[:2])
            derivatives.append(jacobian[2].copy())
        centers.append(np.mean(locations, axis=0))
        jacobians.append(np.mean(derivatives, axis=0))
    coordinates = np.vstack((np.array(centers).T, np.ones(4)))
    center = data.subtree_com[model.body("pelvis").id, :2]
    reference = np.full(4, .25)
    remainder = np.array([*center, 1]) - coordinates @ reference
    fractions = reference + coordinates.T @ np.linalg.solve(coordinates @ coordinates.T, remainder)
    assert min(fractions) > .01, fractions
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    torque = data.qfrc_bias - data.qfrc_passive - weight * (fractions @ np.array(jacobians))
    assert max(np.abs(torque[:6])) < 1e-8, torque[:6]
    motor = {name: float(torque[model.jnt_dofadr[joint]]) for name, joint in body.joints.items()}
    peak = max(abs(value) / model.actuator_ctrlrange[body.actuators[name], 1]
               for name, value in motor.items())
    assert peak <= 1, peak
    return motor, dict(zip(contacts, fractions.tolist())), float(peak)


def hand_y(body, side):
    data = body.data
    right, left = (data.body(f"{part}_shin").xpos[1] for part in ("right", "left"))
    return float(data.body(f"{side}_hand").xpos[1] - (right + left) / 2)


def capture(body, support_map, side, weight, frame_force):
    groups, extra = floor_contacts(body, support_map)
    loads = dict.fromkeys(groups, 0.)
    palm_friction = []
    for group, patches in groups.items():
        for index, _, _, _ in patches:
            mujoco.mj_contactForce(body.model, body.data, index, frame_force)
            loads[group] += float(frame_force[0] / weight)
            if group == f"{side}_palm":
                palm_friction.append(float(body.data.contact[index].friction[0]))
    return loads, extra, min(palm_friction, default=None)


def live_trial(body, support_map, wide, narrow, wide_load, narrow_load, target_inward, seed, reflected, control):
    model, data = body.model, body.data
    mujoco.mj_resetData(model, data)
    wide, narrow = (mirrored_pose(body, pose, reflected) for pose in (wide, narrow))
    wide_load, narrow_load = (mirrored_torques(load, reflected) for load in (wide_load, narrow_load))
    side, other, inward_sign = ("left", "right", -1) if reflected else ("right", "left", 1)
    palm = body.hands[side]
    original_priority, original_friction = model.geom_priority[palm], model.geom_friction[palm].copy()
    if control == "low_friction":
        model.geom_priority[palm] = model.geom_priority[body.floor] + 1
        model.geom_friction[palm, 0] = .03

    data.qpos[:] = wide
    data.qvel[:] = initial_velocity(body, seed, reflected)
    mujoco.mj_forward(model, data)
    start_y = hand_y(body, side)
    start_height = float(data.qpos[2])
    pelvis = data.body("pelvis")
    start_up = pelvis.xmat.reshape(3, 3)[:, 2].copy()
    gravity = abs(model.opt.gravity[2])
    weight = float(model.body_mass.sum() * gravity)
    duration_scale = np.sqrt(model.qpos0[2] / gravity)
    addresses = {name: model.jnt_qposadr[joint] for name, joint in body.joints.items()}
    final_tick = round(DURATION / model.opt.timestep)
    sample_ticks = round(SAMPLE_INTERVAL / model.opt.timestep)
    moving_roll = body.actuators[f"{side}_shoulder_roll"]
    cap = model.actuator_ctrlrange[moving_roll, 1]
    frame_force = np.zeros(6)
    frames = []
    try:
        for tick in range(final_tick + 1):
            time = tick * model.opt.timestep
            inward = ramp(time, .60, .98)
            pose = wide + inward * (narrow - wide)
            targets = {name: pose[address] for name, address in addresses.items()}
            if control == "staged":
                lift = ramp(time, .35, .59) - ramp(time, .92, 1.24)
                lean = ramp(time, .27, .53) - ramp(time, 1.04, 1.35)
                targets[f"{side}_shoulder_pitch"] += np.deg2rad(20 * lift)
                targets[f"{side}_elbow"] += np.deg2rad(30 * lift)
                targets["spine_lower_roll"] -= np.deg2rad(6 * inward_sign * lean)
                targets["spine_upper_roll"] -= np.deg2rad(6 * inward_sign * lean)
            preload = {name: torque + inward * (narrow_load[name] - torque)
                       for name, torque in wide_load.items()}
            posture_servo(body, duration_scale, targets, preload)

            if tick % sample_ticks == 0:
                mujoco.mj_forward(model, data)
                loads, extra, friction = capture(body, support_map, side, weight, frame_force)
                up = pelvis.xmat.reshape(3, 3)[:, 2]
                landmarks = points(body)
                frames.append({
                    "t": round(time, 3),
                    "inward_m": (hand_y(body, side) - start_y) * inward_sign,
                    "clearance_m": lowest_point(body, palm),
                    "other_clearance_m": lowest_point(body, body.hands[other]),
                    "friction": friction, "roll_cap_fraction": float(abs(data.ctrl[moving_roll]) / cap),
                    "loads": {name: round(value, 5) for name, value in loads.items()},
                    "extra_floor_contacts": extra, "drop_m": float(start_height - data.qpos[2]),
                    "tilt_change_rad": float(np.arccos(np.clip(up @ start_up, -1, 1))),
                    "points": [np.round(landmarks[name], 5).tolist() for name in POINTS],
                })
            if tick < final_tick:
                body.step()
    finally:
        model.geom_priority[palm] = original_priority
        model.geom_friction[palm] = original_friction

    final = [frame for frame in frames if frame["t"] >= 2.7]
    repositioned = np.mean([min(frame["loads"].values()) > .01 and frame["inward_m"] >= .04
                            and abs(frame["inward_m"] - target_inward) <= .025 for frame in final])
    other_loaded = all(frame["loads"][f"{other}_palm"] > .01 for frame in frames)
    extra_free = not any(frame["extra_floor_contacts"] for frame in frames)
    drop = max(frame["drop_m"] for frame in frames)
    tilt = max(frame["tilt_change_rad"] for frame in frames)
    friction = sorted({f["friction"] for f in frames if f["friction"] is not None})
    return {
        "seed": seed, "moving": side, "control": control, "final_inward_m": final[-1]["inward_m"],
        "peak_clearance_m": max(frame["clearance_m"] for frame in frames),
        "peak_roll_cap_fraction": max(frame["roll_cap_fraction"] for frame in frames),
        "final_reposition_fraction": float(repositioned), "effective_friction": friction,
        "other_palm_loaded": other_loaded, "extra_free": extra_free, "max_drop_m": drop,
        "max_tilt_rad": tilt,
        "passed": bool(repositioned >= .8 and other_loaded and extra_free and drop <= .08 and tilt <= .45),
        "frames": frames,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    body = SpatialBody(morphology="toddler")
    support_map = register(body)
    assert kneel_pose(body, PARAMETERS)
    wide = body.data.qpos.copy()
    wide_y = hand_y(body, "right")
    wide_contacts, wide_extra = floor_contacts(body, support_map)
    assert all(wide_contacts.values()) and not wide_extra
    wide_load, wide_fractions, wide_cap = four_preload(body, wide_contacts)

    elbow_adr = body.model.jnt_qposadr[body.joints["right_elbow"]]
    tuck_with_extension = wide.copy()
    for elbow in (45, 40, 35, 30, 25):
        tuck_with_extension[elbow_adr] = np.deg2rad(elbow)
        if tripod_candidate(body, tuck_with_extension, (0, 0, -12, (0, 0))):
            break
    else:
        raise RuntimeError("The adducted forelimb cannot reach the floor at the tested elbow angles.")
    narrow = body.data.qpos.copy()
    target_inward = hand_y(body, "right") - wide_y
    narrow_contacts, narrow_extra = floor_contacts(body, support_map)
    assert all(narrow_contacts.values()) and not narrow_extra
    narrow_load, narrow_fractions, narrow_cap = four_preload(body, narrow_contacts)
    print("static target inward m", target_inward, "elbow degrees", elbow,
          "load fractions", narrow_fractions, "peak cap", narrow_cap, flush=True)

    trial_args = body, support_map, wide, narrow, wide_load, narrow_load, target_inward
    runs = [live_trial(*trial_args, seed, reflected, control)
            for control, seed, reflected in product(CONTROLS, SEEDS, (False, True))]
    for run in runs:
        print({name: value for name, value in run.items() if name != "frames"}, flush=True)
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"points": POINTS, "target_inward_m": target_inward, "narrow_elbow_deg": elbow,
                   "wide_fractions": wide_fractions, "wide_peak_cap": wide_cap,
                   "narrow_fractions": narrow_fractions, "narrow_peak_cap": narrow_cap, "runs": runs},
                  file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
