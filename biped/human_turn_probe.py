"""Prescribed human yaw poses and a fixed replay of ideal goal bearings."""
import argparse
import json
from math import atan2, cos, pi, sin
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, REFLECT, SIDES, opposite, points, pose
from human_turn import TurnWish, diagnostic_desired_heading_rad, head_to_pelvis, sense_turn, turn_wish
from spatial_body import SpatialBody


SEEDS = (63, 109, 157)
TOL = 1e-10
YAW_BODIES = ("pelvis", "chest", "head", "left_foot", "right_foot")
WIRING = (("straight", 1), ("one_seam", -1), ("two_seams", 1), ("body_side_swap", -1))


def rotation(body, name):
    return body.data.body(name).xmat.reshape(3, 3)


def set_pose(body, joint_degrees, pelvis_yaw_deg=0):
    pose(body, joint_degrees)
    root = body.model.joint("root").qposadr[0]
    quat = body.data.qpos[root + 3:root + 7]
    mujoco.mju_axisAngle2Quat(quat, np.array([0., 0., 1.]), np.deg2rad(pelvis_yaw_deg))
    mujoco.mj_forward(body.model, body.data)


def measure(body):
    headings = {}
    for name in YAW_BODIES:
        x, y, _ = rotation(body, name)[:, 0]
        headings[name] = atan2(y, x)
    clearance = {}
    for side in SIDES:
        sole = body.feet[side]
        vertical = body.data.geom_xmat[sole].reshape(3, 3)[2]
        clearance[side] = float(body.data.geom_xpos[sole, 2] -
                                abs(vertical) @ body.model.geom_size[sole])
    return {
        "heading_rad": headings,
        "landmarks_m": {name: point.tolist() for name, point in points(body).items()},
        "sagittal_joints_rad": {
            name: value for name, value in body.angles().items()
            if name.endswith(("_pitch", "_knee", "_elbow"))
        },
        "sole_clearance_m": clearance,
    }


def reflect_joints(angles):
    return {opposite(name): -angle if not name.startswith(("left_", "right_"))
            and name.endswith(("_roll", "_yaw")) else angle
            for name, angle in angles.items()}


def yaw_checks(body):
    amount = 12.
    cases = (
        ("left_hip", {"left_hip_yaw": amount}, 0, {"left_foot"}),
        ("right_hip", {"right_hip_yaw": amount}, 0, {"right_foot"}),
        ("upper_spine", {"spine_upper_yaw": amount}, 0, {"chest", "head"}),
        ("pelvis", {}, amount, set(YAW_BODIES)),
    )
    readings = []
    for name, joints, root_yaw, expected_bodies in cases:
        set_pose(body, joints, root_yaw)
        measured = measure(body)
        expected = -amount if name == "right_hip" else amount
        error = max(abs(yaw - (np.deg2rad(expected) if part in expected_bodies else 0))
                    for part, yaw in measured["heading_rad"].items())
        readings.append({"pose": name, "heading_rad": measured["heading_rad"],
                         "expected_heading_error_rad": float(error)})
    return readings


def head_ray_for(body, pelvis_ray):
    # Simulator truth is used to generate a replay input from a fixed scene.
    return rotation(body, "head").T @ rotation(body, "pelvis") @ pelvis_ray


def run_seed(body, seed):
    random = np.random.default_rng(seed)
    joints = {
        f"{segment}_{axis}": float(random.uniform(-limit, limit))
        for segment in ("neck", "spine_upper", "spine_lower")
        for axis, limit in (("yaw", 13), ("roll", 7), ("pitch", 10))
    }
    joints.update(left_hip_pitch=32, left_hip_roll=12, left_hip_yaw=9,
                  left_knee=-28, left_ankle_pitch=8, right_knee=-10)
    root_yaw = float(random.uniform(-30, 30))
    set_pose(body, joints, root_yaw)
    original = measure(body)
    replays = []
    for deg in (-23, -8, 8, 23):
        bearing = np.deg2rad(deg)
        target = np.array([cos(bearing), sin(bearing), random.uniform(-.25, .25)])
        head_ray = head_ray_for(body, target)
        angles = body.angles()
        reconstructed = head_to_pelvis(head_ray, angles)
        one_seam = reconstructed * REFLECT
        two_seams = one_seam * REFLECT
        replays.append({
            "bearing_expected_rad": float(bearing),
            "target_pelvis_ray": target.tolist(),
            "head_ray": head_ray.tolist(),
            "reconstructed_pelvis_ray": list(reconstructed),
            "one_seam_ray": one_seam.tolist(),
            "two_seams_ray": two_seams.tolist(),
            "needs": [{
                "need": need,
                "raw_head": vars(turn_wish(head_ray, need)),
                "straight": vars(sense_turn(head_ray, angles, need)),
                "one_seam": vars(turn_wish(one_seam, need)),
                "two_seams": vars(turn_wish(two_seams, need)),
            } for need in (0., .4, .8)],
        })

    set_pose(body, reflect_joints(joints), -root_yaw)
    mirrored = measure(body)
    for row in replays:
        reflected_target = np.array(row["target_pelvis_ray"]) * REFLECT
        reflected_head = head_ray_for(body, reflected_target)
        row["mirrored_head_ray"] = reflected_head.tolist()
        for arm in row["needs"]:
            arm["body_side_swap"] = vars(sense_turn(reflected_head, body.angles(), arm["need"]))

    deltas = {
        "landmark_m": max(
            np.max(abs(mirrored["landmarks_m"][opposite(name)] -
                       np.array(original["landmarks_m"][name]) * REFLECT)) for name in POINTS),
        "body_heading_rad": max(abs(mirrored["heading_rad"][opposite(name)] + heading)
                                for name, heading in original["heading_rad"].items()),
        "sagittal_joint_rad": max(abs(mirrored["sagittal_joints_rad"][opposite(name)] - angle)
                                  for name, angle in original["sagittal_joints_rad"].items()),
        "clearance_m": max(abs(mirrored["sole_clearance_m"][other] -
                               original["sole_clearance_m"][side])
                           for side, other in zip(SIDES, reversed(SIDES))),
    }
    return {"seed": seed, "angles_deg": joints, "pelvis_yaw_deg": root_yaw,
            "pose": original, "mirrored_pose": mirrored,
            "reflection_errors": {name: float(error) for name, error in deltas.items()},
            "bearing_replay": replays}


def controls(body):
    set_pose(body, {"spine_upper_yaw": 20})
    bearing = np.deg2rad(8)
    head_ray = head_ray_for(body, [cos(bearing), sin(bearing), 0.])
    return {
        "head_swivel_goal_bearing_rad": float(bearing),
        "head_swivel_raw": vars(turn_wish(head_ray, .8)),
        "head_swivel_corrected": vars(sense_turn(head_ray, body.angles(), .8)),
        "missing": vars(sense_turn(None, body.angles(), .8)),
        "behind": vars(turn_wish((-1., 0., 0.), .8)),
        "aligned": vars(turn_wish((1., 0., 0.), .8)),
    }


def failures(result):
    failed = []
    for pose_row in result["yaw_poses"]:
        if pose_row["expected_heading_error_rad"] > TOL:
            failed.append(f'{pose_row["pose"]} yaw axis')
    if result["ankle_yaw"]:
        failed.append("unexpected ankle yaw actuator")
    for trial in result["replays"]:
        seed = trial["seed"]
        for name, error in trial["reflection_errors"].items():
            if error > TOL:
                failed.append(f"{seed} {name} reflection")
        for row in trial["bearing_replay"]:
            target = np.array(row["target_pelvis_ray"])
            bearing = row["bearing_expected_rad"]
            for key, expected_ray in (
                ("reconstructed_pelvis_ray", target),
                ("one_seam_ray", target * REFLECT),
                ("two_seams_ray", target),
                ("mirrored_head_ray", np.array(row["head_ray"]) * REFLECT),
            ):
                if not np.allclose(row[key], expected_ray, rtol=0, atol=TOL):
                    failed.append(f"{seed} {bearing} {key}")
            for arm in row["needs"]:
                for key, sign in WIRING:
                    read = arm[key]
                    expected = sign * bearing
                    if (read["bearing_rad"] is None or
                            abs(read["bearing_rad"] - expected) > TOL or
                            abs(read["lateral_wish"] - arm["need"] * sin(expected)) > TOL):
                        failed.append(f'{seed} {bearing} {arm["need"]} {key}')
    control = result["controls"]
    corrected = control["head_swivel_corrected"]["bearing_rad"]
    if (control["head_swivel_raw"]["lateral_wish"] >= 0 or
            corrected is None or abs(corrected - control["head_swivel_goal_bearing_rad"]) > TOL):
        failed.append("head swivel")
    for key, bearing in (("missing", None), ("behind", None), ("aligned", 0.)):
        if control[key] != {"bearing_rad": bearing, "lateral_wish": 0.}:
            failed.append(key)
    return failed


def heading_checks(replays):
    checks = []
    for trial in replays:
        for row in trial["bearing_replay"]:
            bearing = row["bearing_expected_rad"]
            for arm in row["needs"]:
                for key, sign in WIRING:
                    wish = TurnWish(**arm[key])
                    start = sign * (pi - .001)
                    desired = diagnostic_desired_heading_rad(start, wish, .25)
                    delta = atan2(sin(desired - start), cos(desired - start))
                    checks.append({
                        "seed": trial["seed"], "bearing_rad": bearing, "need": arm["need"],
                        "wiring": key, "start_rad": start, "desired_rad": desired,
                        "delta_rad": delta, "expected_delta_rad": .25 * arm["need"] * sin(sign * bearing),
                    })
    error = max(abs(row["delta_rad"] - row["expected_delta_rad"]) for row in checks)
    neutral = all(diagnostic_desired_heading_rad(.75, turn_wish(ray, .8), .25) == .75
                  for ray in (None, (1., 0., 0.)))
    return {"max_delta_error_rad": error, "checks": checks}, (
        error <= TOL and neutral and all(-pi <= row["desired_rad"] < pi for row in checks)
    )


def write_report(path, report):
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, allow_nan=False)
        file.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new JSON report path")
    parser.add_argument("--heading-out", type=Path, help="new JSON report for the optional heading bridge")
    args = parser.parse_args()
    body = SpatialBody(morphology="human")
    result = {
        "evidence": "prescribed poses and fixed replay",
        "mujoco": mujoco.__version__,
        "numpy": np.__version__,
        "yaw_poses": yaw_checks(body),
        "ankle_yaw": [name for name in body.actuators if name.endswith("ankle_yaw")],
        "replays": [run_seed(body, seed) for seed in SEEDS],
        "controls": controls(body),
    }
    result["failures"] = failures(result)
    write_report(args.out, result)
    print(f"{len(result['failures'])} failed checks across {len(SEEDS)} seeds; {args.out}")
    heading_passed = True
    if args.heading_out is not None:
        heading, heading_passed = heading_checks(result["replays"])
        write_report(args.heading_out, heading)
        print(f"Heading bridge max error {heading['max_delta_error_rad']:.3g} rad; {args.heading_out}")
    return bool(result["failures"]) or not heading_passed


if __name__ == "__main__":
    raise SystemExit(main())
