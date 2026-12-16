"""Fixture search and live palm / knee-region support screen on the toddler."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from spatial_body import SpatialBody
from toddler_four_support_probe import lowest_point, set_angles
from toddler_stance_probe import (DURATION, SAMPLE_INTERVAL, SEEDS, SHOVE_END, SHOVE_START,
                                  initial_velocity, posture_servo)


SIDES = ("right", "left")
KNEE_REGION_M = .06
SIDE_GROUPS = tuple(f"{side}_{region}" for region in ("palm", "rear") for side in SIDES)
POSE_GRID = (
    (55, 65, 75, 85, 95),      # pelvis pitch
    (-22, -10, 0, 10, 22),    # thigh direction from downward
    (94, 105, 117, 129),       # shin direction from downward
    ((-16, -14), (-8, -8), (0, 0), (12, 12), (25, 20)),
    (5, 15, 30, 45),           # elbow flexion
)


def register(body):
    support_map = {geom: (f"{side}_palm", "hand", None) for side, geom in body.hands.items()}
    for side in SIDES:
        knee = body.joints[f"{side}_knee"]
        for segment in ("thigh", "shin"):
            geom = int(body.model.body(f"{side}_{segment}").geomadr[0])
            support_map[geom] = (f"{side}_rear", segment, knee)
    return support_map


def floor_contacts(body, support_map):
    groups = {name: [] for name in SIDE_GROUPS}
    extra = set()
    for index, contact in enumerate(body.data.contact):
        if contact.geom1 == body.floor:
            geom = int(contact.geom2)
        elif contact.geom2 == body.floor:
            geom = int(contact.geom1)
        else:
            continue
        if geom not in support_map:
            extra.add(body.model.body(body.model.geom_bodyid[geom]).name)
            continue
        group, segment, knee = support_map[geom]
        distance = None if knee is None else float(np.linalg.norm(contact.pos - body.data.xanchor[knee]))
        if distance is not None and distance > KNEE_REGION_M:
            extra.add(f"{group}_{segment}_away_from_knee")
            continue
        groups[group].append((index, geom, segment, distance))
    return groups, sorted(extra)


def capsule_bottom(body, geom):
    model, data = body.model, body.data
    radius, half_length = model.geom_size[geom, :2]
    return float(data.geom_xpos[geom, 2] - radius - half_length * abs(data.geom_xmat[geom, 8]))


def kneel_pose(body, parameters):
    """Set a candidate from sagittal angles, then bring all four patches down."""
    pelvis, thigh, shin, (spine_lower, spine_upper), elbow = parameters
    data = body.data
    mujoco.mj_resetData(body.model, data)
    mujoco.mju_axisAngle2Quat(data.qpos[3:7], np.array([0., 1., 0.]), np.deg2rad(pelvis))
    angles = {"spine_lower_pitch": spine_lower, "spine_upper_pitch": spine_upper, "neck_pitch": -35}
    for side in SIDES:
        angles.update({f"{side}_hip_pitch": pelvis - thigh, f"{side}_knee": thigh - shin,
                       f"{side}_ankle_pitch": 15, f"{side}_elbow": elbow})
    for name, value in angles.items():
        bounds = np.rad2deg(body.model.jnt_range[body.joints[name]])
        if not bounds[0] <= value <= bounds[1]:
            return False
    set_angles(body, angles)
    rear_geoms = [int(body.model.body(f"right_{segment}").geomadr[0]) for segment in ("thigh", "shin")]

    def palm_gap(shoulder):
        set_angles(body, {f"{side}_shoulder_pitch": shoulder for side in SIDES})
        mujoco.mj_kinematics(body.model, data)
        rear_bottom = min(capsule_bottom(body, geom) for geom in rear_geoms)
        return lowest_point(body, body.hands["right"]) - rear_bottom, rear_bottom

    # Find all height matches. Select the lower shoulder rotation if both
    # forward and backward arm extension could reach the floor.
    shoulders = np.linspace(-54, 164, 15)
    gaps = [palm_gap(shoulder)[0] for shoulder in shoulders]
    bracket = next(((lo, hi, gap) for lo, hi, gap, following in
                    zip(shoulders, shoulders[1:], gaps, gaps[1:]) if gap * following <= 0), None)
    if bracket is None:
        return False
    lo, hi, low_gap = bracket
    for _ in range(20):
        median = (lo + hi) / 2
        if palm_gap(median)[0] * low_gap > 0:
            lo = median
        else:
            hi = median
    _, rear_bottom = palm_gap((lo + hi) / 2)
    data.qpos[2] -= rear_bottom + .0005
    mujoco.mj_forward(body.model, data)
    return True


def allocation(body, contacts):
    """Static balanced allocation and friction counterfactual, from physics only."""
    model, data = body.model, body.data
    jacobians = {}
    centers = {}
    for group, points in contacts.items():
        for index, geom, _, _ in points:
            point = data.contact[index].pos.copy()
            point[2] = 0
            jacobian = np.zeros((3, model.nv))
            mujoco.mj_jac(model, data, jacobian, None, point, int(model.geom_bodyid[geom]))
            centers.setdefault(group, []).append(point)
            jacobians.setdefault(group, []).append(jacobian)
    front = np.mean([point[0] for group in centers if group.endswith("_palm") for point in centers[group]])
    rear = np.mean([point[0] for group in centers if group.endswith("_rear") for point in centers[group]])
    center = data.subtree_com[model.body("pelvis").id, 0]
    if front - rear < .05 or not rear < center < front:
        return None

    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    palm_fraction = float((center - rear) / (front - rear))
    force_from_joint = data.qfrc_bias - data.qfrc_passive
    paired_fore_aft = np.zeros(model.nv)
    vertical = np.zeros(model.nv)
    friction_bounds = []
    for group, matrices in jacobians.items():
        jacobian = np.mean(matrices, axis=0)
        front_group = group.endswith("_palm")
        normal = .5 * weight * (palm_fraction if front_group else 1 - palm_fraction)
        vertical += normal * jacobian[2]
        paired_fore_aft += jacobian[0] * (1 if front_group else -1)
        geom_friction = min(min(model.geom_friction[geom, 0], model.geom_friction[body.floor, 0])
                            for _, geom, _, _ in contacts[group])
        friction_bounds.append(normal * geom_friction)

    support_torque = force_from_joint - vertical
    if max(np.abs(support_torque[:6])) > 1e-8 or max(np.abs(paired_fore_aft[:6])) > 1e-8:
        return None
    names = list(body.actuators)
    dofs = [model.jnt_dofadr[body.joints[name]] for name in names]
    caps = np.array([model.actuator_ctrlrange[body.actuators[name], 1] for name in names])

    def summarize(torque, force):
        usage = np.abs(torque[dofs]) / caps
        peak = int(np.argmax(usage))
        return {"limit_fraction": float(usage[peak]), "limiting_joint": names[peak],
                "fore_aft_per_palm_n": float(force), "torque_nm": dict(zip(names, torque[dofs].tolist()))}

    vertical_result = summarize(support_torque, 0)
    friction_limit = min(friction_bounds)
    force_levels = np.linspace(-friction_limit, friction_limit, 101)
    usage = (support_torque[dofs][None, :] - force_levels[:, None] * paired_fore_aft[dofs]) / caps
    friction_force = force_levels[np.argmin(np.max(np.abs(usage), axis=1))]
    friction_result = summarize(support_torque - friction_force * paired_fore_aft, friction_force)
    return {"front_fraction": palm_fraction, "fore_aft_span_m": float(front - rear),
            "vertical": vertical_result, "friction": friction_result}


def select_pose(body, support_map, policy):
    candidates = []
    counts = dict(total=0, height_match=0, contact_match=0, balanced=0)
    for parameters in product(*POSE_GRID):
        counts["total"] += 1
        if not kneel_pose(body, parameters):
            continue
        counts["height_match"] += 1
        contacts, extra = floor_contacts(body, support_map)
        if extra or not all(contacts.values()):
            continue
        counts["contact_match"] += 1
        loads = allocation(body, contacts)
        if loads is None:
            continue
        counts["balanced"] += 1
        candidates.append((parameters, loads))
    if not candidates:
        raise RuntimeError(f"No feasible support pose: {counts}")
    vertical_best = min(candidates, key=lambda pose: pose[1]["vertical"]["limit_fraction"])
    friction_best = min(candidates, key=lambda pose: pose[1]["friction"]["limit_fraction"])
    feasible = [pose for pose in candidates if pose[1]["vertical"]["limit_fraction"] < 1]
    chosen = vertical_best if feasible else friction_best
    if policy == "margin" and feasible:
        chosen = max(feasible, key=lambda pose: min(pose[1]["front_fraction"], 1 - pose[1]["front_fraction"])
                     * pose[1]["fore_aft_span_m"])
    return chosen, vertical_best, friction_best, counts


def trial(body, support_map, parameters, loads, seed, reflected, controller, shove):
    model, data = body.model, body.data
    assert kneel_pose(body, parameters)
    duration_scale = np.sqrt(model.qpos0[2] / abs(model.opt.gravity[2]))
    targets = body.angles()
    allocation_type = "vertical" if loads["vertical"]["limit_fraction"] < 1 else "friction"
    preload = loads[allocation_type]["torque_nm"] if controller == "preload" else {}
    data.qvel[:] = initial_velocity(body, seed, reflected)
    pelvis = data.body("pelvis")
    start_height = float(data.qpos[2])
    start_up = pelvis.xmat.reshape(3, 3)[:, 2].copy()
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    steps = round(DURATION / model.opt.timestep)
    sample_ticks = round(SAMPLE_INTERVAL / model.opt.timestep)
    shove_ticks = range(round(SHOVE_START / model.opt.timestep), round(SHOVE_END / model.opt.timestep))
    frames = []
    force = np.zeros(6)
    for tick in range(steps + 1):
        data.xfrc_applied[pelvis.id, 1] = .15 * shove * weight if tick in shove_ticks else 0
        if controller != "passive":
            posture_servo(body, duration_scale, targets, preload)
        if tick % sample_ticks == 0:
            mujoco.mj_forward(model, data)
            contacts, extra = floor_contacts(body, support_map)
            support = dict.fromkeys(SIDE_GROUPS, 0.)
            surfaces = {}
            for group, points in contacts.items():
                for index, _, segment, distance in points:
                    mujoco.mj_contactForce(model, data, index, force)
                    support[group] += float(force[0] / weight)
                    if force[0] > 0 and distance is not None:
                        surfaces.setdefault(group, {})[segment] = round(distance, 5)
            up = pelvis.xmat.reshape(3, 3)[:, 2]
            frames.append({
                "t": round(data.time, 3),
                "support": {name: round(value, 5) for name, value in support.items()},
                "rear_surfaces_m_from_knee": surfaces, "extra_floor_contacts": extra,
                "drop": float(start_height - data.qpos[2]),
                "tilt_change": float(np.arccos(np.clip(up @ start_up, -1, 1))),
            })
        if tick < steps:
            body.step()

    settled = [frame for frame in frames if frame["t"] >= .2]
    fraction = np.mean([min(frame["support"].values()) > .01 for frame in settled])
    max_drop = max(frame["drop"] for frame in frames)
    max_tilt = max(frame["tilt_change"] for frame in frames)
    only_four_supports = not any(frame["extra_floor_contacts"] for frame in frames)
    return {
        "seed": seed, "reflected": reflected, "controller": controller, "shove": shove,
        "four_support_fraction": float(fraction), "max_drop": max_drop, "max_tilt": max_tilt,
        "only_four_supports": only_four_supports,
        "held": bool(fraction >= .80 and max_drop <= .08 and max_tilt <= .45 and only_four_supports),
        "frames": frames,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pose-policy", choices=("effort", "margin"), default="effort")
    parser.add_argument("--shove", action="store_true", help="test mirrored shoves with the preload only")
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    body = SpatialBody(morphology="toddler")
    support_map = register(body)
    chosen, vertical, friction, counts = select_pose(body, support_map, args.pose_policy)
    parameters, loads = chosen
    print("static search", counts, "selected", parameters, "load fractions",
          {kind: loads[kind]["limit_fraction"] for kind in ("vertical", "friction")})
    controllers = ("preload",) if args.shove else ("passive", "servo", "preload")
    runs = [trial(body, support_map, parameters, loads, seed, reflected, controller,
                  (1 if not reflected else -1) if args.shove else 0)
            for controller, seed, reflected in product(controllers, SEEDS, (False, True))]
    for run in runs:
        print(run["controller"], run["seed"], run["reflected"], run["held"],
              round(run["four_support_fraction"], 3), round(run["max_drop"], 3),
              round(run["max_tilt"], 3), run["only_four_supports"])
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"pose_policy": args.pose_policy, "pose_search": counts, "selected": chosen,
                   "best_vertical": vertical, "best_friction": friction, "runs": runs},
                  file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
