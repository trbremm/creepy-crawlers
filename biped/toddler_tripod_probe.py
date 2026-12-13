"""Find a static toddler tripod and test holding, entering and leaving it."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, points
from spatial_body import SpatialBody
from toddler_body_probe import reflected_joint
from toddler_four_support_probe import lowest_point, set_angles
from toddler_kneel_probe import allocation, capsule_bottom, floor_contacts, kneel_pose, register
from toddler_palm_lift_probe import PARAMETERS, ramp
from toddler_stance_probe import DURATION, SAMPLE_INTERVAL, SEEDS, initial_velocity, posture_servo


ROLLS = (-5, 0, 5, 10, 15, 17)
ADDUCTION = (-15, -12, -9, -6, -3, 0)
RAISE_ANGLES = ((20, 30), (30, 45))
SUPPORT = ("right_palm", "right_rear", "left_rear")
MOVING = "left_palm"
MIN_LOAD = .01
MIN_CLEARANCE = .003


def tripod_candidate(body, tuck, parameters):
    """Keep the known rear anchors and close the planted palm's floor gap."""
    data = body.data
    data.qpos[:] = tuck
    lower_roll, upper_roll, shoulder_roll, (left_shoulder, left_elbow) = parameters
    set_angles(body, {"spine_lower_roll": lower_roll, "spine_upper_roll": upper_roll,
                      "right_shoulder_roll": shoulder_roll})
    for name, increment in (("left_shoulder_pitch", left_shoulder), ("left_elbow", left_elbow)):
        joint = body.joints[name]
        adr = body.model.jnt_qposadr[joint]
        data.qpos[adr] = min(tuck[adr] + np.deg2rad(increment), body.model.jnt_range[joint, 1])
    right_pitch = np.rad2deg(tuck[body.model.jnt_qposadr[body.joints["right_shoulder_pitch"]]])
    rear_geoms = [int(body.model.body(f"right_{segment}").geomadr[0]) for segment in ("shin", "thigh")]

    def gap(shoulder):
        set_angles(body, {"right_shoulder_pitch": shoulder})
        mujoco.mj_kinematics(body.model, data)
        rear_bottom = min(capsule_bottom(body, geom) for geom in rear_geoms)
        return lowest_point(body, body.hands["right"]) - rear_bottom

    candidates = np.linspace(max(-54, right_pitch - 50), min(164, right_pitch + 50), 13)
    gaps = [gap(angle) for angle in candidates]
    brackets = [(lo, hi, value) for lo, hi, value, following in
                zip(candidates, candidates[1:], gaps, gaps[1:]) if value * following <= 0]
    if not brackets:
        return False
    lo, hi, low_gap = min(brackets, key=lambda bracket: abs(np.mean(bracket[:2]) - right_pitch))
    for _ in range(20):
        middle = (lo + hi) / 2
        if gap(middle) * low_gap > 0:
            lo = middle
        else:
            hi = middle
    gap((lo + hi) / 2)
    mujoco.mj_forward(body.model, data)
    return True


def tripod_wrench(body, contacts):
    """Vertical contacts balance body weight, roll and pitch about the free root."""
    model, data = body.model, body.data
    centers = []
    jacobians = []
    for group in SUPPORT:
        xy_samples = []
        jacobian_samples = []
        for index, geom, _, _ in contacts[group]:
            point = data.contact[index].pos.copy()
            point[2] = 0
            jacobian = np.zeros((3, model.nv))
            mujoco.mj_jac(model, data, jacobian, None, point, int(model.geom_bodyid[geom]))
            xy_samples.append(point[:2])
            jacobian_samples.append(jacobian[2].copy())
        centers.append(np.mean(xy_samples, axis=0))
        jacobians.append(np.mean(jacobian_samples, axis=0))

    xy = np.array(centers)
    coordinates = np.vstack((xy.T, np.ones(3)))
    determinant = abs(np.linalg.det(coordinates))
    if determinant < 1e-8:
        return None
    com = data.subtree_com[model.body("pelvis").id, :2].copy()
    fractions = np.linalg.solve(coordinates, [*com, 1])
    opposite_length = np.linalg.norm(np.roll(xy, 1, axis=0) - np.roll(xy, 2, axis=0), axis=1)
    margin = float(min(fractions * determinant / opposite_length))

    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    torque = data.qfrc_bias - data.qfrc_passive - weight * (fractions @ np.array(jacobians))
    names = list(body.actuators)
    dofs = [model.jnt_dofadr[body.joints[name]] for name in names]
    caps = np.array([model.actuator_ctrlrange[body.actuators[name], 1] for name in names])
    peak = int(np.argmax(np.abs(torque[dofs]) / caps))
    return {
        "support_xy_m": dict(zip(SUPPORT, xy.tolist())), "com_xy_m": com.tolist(),
        "forces_weight_fraction": dict(zip(SUPPORT, fractions.tolist())),
        "minimum_load_fraction": float(min(fractions)), "edge_margin_m": margin,
        "free_root_residual": float(max(np.abs(torque[:6]))),
        "peak_motor": names[peak], "peak_limit_fraction": float(abs(torque[dofs[peak]]) / caps[peak]),
        "preload_nm": dict(zip(names, torque[dofs].tolist())),
    }


def find_tripod(body, tuck, support_map):
    passing = []
    contacts_found = []
    counts = dict(candidates=0, height_match=0, geometry=0, balanced=0, positive=0, capped=0, strict=0)
    for parameters in product(ROLLS, ROLLS, ADDUCTION, RAISE_ANGLES):
        counts["candidates"] += 1
        if not tripod_candidate(body, tuck, parameters):
            continue
        counts["height_match"] += 1
        contacts, extra = floor_contacts(body, support_map)
        clearance = lowest_point(body, body.hands["left"])
        if extra or contacts[MOVING] or not all(contacts[name] for name in SUPPORT) or clearance < MIN_CLEARANCE:
            continue
        counts["geometry"] += 1
        wrench = tripod_wrench(body, contacts)
        if wrench is None or wrench["free_root_residual"] > 1e-8:
            continue
        counts["balanced"] += 1
        wrench.update(palm_clearance_m=clearance, parameters=parameters,
                      physical_rear_surfaces={name: {segment: distance for _, _, segment, distance in contacts[name]}
                                              for name in SUPPORT if name.endswith("_rear")})
        candidate = (body.data.qpos.copy(), wrench)
        contacts_found.append(candidate)
        if wrench["minimum_load_fraction"] >= 0:
            counts["positive"] += 1
            if wrench["peak_limit_fraction"] <= 1:
                counts["capped"] += 1
                passing.append(candidate)
                counts["strict"] += wrench["minimum_load_fraction"] > MIN_LOAD
    strict = [candidate for candidate in passing if candidate[1]["minimum_load_fraction"] > MIN_LOAD]
    viable = strict or passing
    strongest = max(contacts_found, key=lambda item: item[1]["edge_margin_m"], default=None)
    selected = max(viable, key=lambda item: item[1]["edge_margin_m"], default=None)
    return selected, counts, None if strongest is None else strongest[1], bool(passing and not strict)


def mirrored_pose(body, qpos, reflected):
    if not reflected:
        return qpos
    mirror = qpos.copy()
    mirror[[1, 4, 6]] *= -1
    for name, joint in body.joints.items():
        other, sign = reflected_joint(name)
        mirror[body.model.jnt_qposadr[body.joints[other]]] = sign * qpos[body.model.jnt_qposadr[joint]]
    return mirror


def mirrored_torques(torques, reflected):
    if not reflected:
        return torques
    return {other: sign * torque for joint, torque in torques.items()
            for other, sign in (reflected_joint(joint),)}


def frame_streak(frames, flag):
    longest = current = 0
    for frame in frames:
        current = current + 1 if frame[flag] else 0
        longest = max(longest, current)
    return max(0, longest - 1) * SAMPLE_INTERVAL


def trial(body, support_map, tuck, tripod, tuck_load, tripod_load, seed, reflected, mode):
    model, data = body.model, body.data
    mujoco.mj_resetData(model, data)
    tuck = mirrored_pose(body, tuck, reflected)
    tripod = mirrored_pose(body, tripod, reflected)
    tuck_load = mirrored_torques(tuck_load, reflected)
    tripod_load = mirrored_torques(tripod_load, reflected)
    starting = tuck if mode == "enter_return" else tripod
    data.qpos[:] = starting
    data.qvel[:] = initial_velocity(body, seed, reflected)
    mujoco.mj_forward(model, data)
    moving = "right_palm" if reflected else MOVING
    supported = [name for name in support_map.values() if name[0] != moving]
    supported = set(group for group, _, _ in supported)
    start_height = float(data.qpos[2])
    pelvis = data.body("pelvis")
    start_up = pelvis.xmat.reshape(3, 3)[:, 2].copy()
    gravity = abs(model.opt.gravity[2])
    weight = float(model.body_mass.sum() * gravity)
    duration_scale = np.sqrt(model.qpos0[2] / gravity)
    addresses = {name: model.jnt_qposadr[joint] for name, joint in body.joints.items()}
    final_tick = round(DURATION / model.opt.timestep)
    sample_ticks = round(SAMPLE_INTERVAL / model.opt.timestep)
    force = np.zeros(6)
    frames = []
    for tick in range(final_tick + 1):
        time = tick * model.opt.timestep
        if mode == "enter_return":
            fraction = ramp(time, .45, 1.20) - ramp(time, 1.70, 2.45)
        elif mode == "return":
            fraction = 1 - ramp(time, .65, 1.55)
        elif mode == "early_return":
            fraction = 1 - ramp(time, .28, .98)
        else:
            fraction = 1.
        pose = tuck + fraction * (tripod - tuck)
        if mode != "passive":
            targets = {name: pose[address] for name, address in addresses.items()}
            preload = {name: torque + fraction * (tripod_load[name] - torque)
                       for name, torque in tuck_load.items()}
            posture_servo(body, duration_scale, targets, preload)

        if tick % sample_ticks == 0:
            mujoco.mj_forward(model, data)
            contacts, extra = floor_contacts(body, support_map)
            loads = dict.fromkeys(contacts, 0.)
            for group, patches in contacts.items():
                for index, _, _, _ in patches:
                    mujoco.mj_contactForce(model, data, index, force)
                    loads[group] += float(force[0] / weight)
            clearance = lowest_point(body, body.hands[moving.split("_")[0]])
            up = pelvis.xmat.reshape(3, 3)[:, 2]
            landmarks = points(body)
            frames.append({
                "t": round(time, 3), "support": {name: round(value, 5) for name, value in loads.items()},
                "palm_clearance_m": clearance, "extra_contacts": extra,
                "three_support": bool(clearance >= MIN_CLEARANCE and not contacts[moving] and not extra
                                      and all(loads[group] > MIN_LOAD for group in supported)),
                "four_support": bool(min(loads.values()) > MIN_LOAD and not extra),
                "drop": float(start_height - data.qpos[2]),
                "tilt_change": float(np.arccos(np.clip(up @ start_up, -1, 1))),
                "points": [np.round(landmarks[name], 5).tolist() for name in POINTS],
            })
        if tick < final_tick:
            body.step()

    max_drop = max(frame["drop"] for frame in frames)
    max_tilt = max(frame["tilt_change"] for frame in frames)
    free = not any(frame["extra_contacts"] for frame in frames)
    settled = [frame for frame in frames if frame["t"] >= .2]
    three_fraction = np.mean([frame["three_support"] for frame in settled])
    streak = frame_streak(frames, "three_support")
    returned = np.mean([frame["four_support"] for frame in frames if frame["t"] >= 2.7])
    target_held = three_fraction >= .80 if mode in {"pose", "passive"} else streak >= .16 and returned >= .80
    return {
        "seed": seed, "reflected": reflected, "mode": mode, "moving": moving,
        "three_support_fraction": float(three_fraction), "three_support_streak_s": round(streak, 3),
        "returned_fraction": float(returned), "max_drop": max_drop, "max_tilt": max_tilt,
        "extra_free": free, "passed": bool(target_held and free and max_drop <= .08 and max_tilt <= .45),
        "frames": frames,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--transient-path", action="store_true", help="compare early return and direct entry")
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    body = SpatialBody(morphology="toddler")
    support_map = register(body)
    assert kneel_pose(body, PARAMETERS)
    tuck = body.data.qpos.copy()
    tuck_contacts, _ = floor_contacts(body, support_map)
    tuck_load = allocation(body, tuck_contacts)["vertical"]["torque_nm"]
    selected, counts, strongest, relaxed = find_tripod(body, tuck, support_map)
    print("static search", counts, "relaxed", relaxed, flush=True)
    runs = []
    result = {"points": POINTS, "search": counts, "closest": strongest, "relaxed": relaxed,
              "selected": None, "runs": runs}
    if selected is not None:
        tripod, witness = selected
        result["selected"] = witness
        result["tripod_qpos_rad"] = tripod.tolist()
        print("selected", {name: value for name, value in witness.items() if name != "preload_nm"}, flush=True)
        args_by_trial = (body, support_map, tuck, tripod, tuck_load, witness["preload_nm"])
        modes = ["enter_return", "early_return"] if args.transient_path else ["passive", "pose"]
        while modes:
            mode = modes.pop(0)
            batch = [trial(*args_by_trial, seed, reflected, mode) for seed, reflected in product(SEEDS, (False, True))]
            for run in batch:
                print({name: value for name, value in run.items() if name != "frames"}, flush=True)
            runs.extend(batch)
            if mode == "pose" and any(run["passed"] for run in batch):
                modes.extend(("enter_return", "return"))
    with args.out.open("x", encoding="utf-8") as file:
        json.dump(result, file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
