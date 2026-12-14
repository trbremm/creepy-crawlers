"""Screen a hands-and-feet support posture on the same spatial toddler."""

import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, SIDES, points
from spatial_body import SpatialBody
from toddler_stance_probe import (DURATION, SAMPLE_INTERVAL, SEEDS, SHOVE_END, SHOVE_START,
                                  initial_velocity, posture_servo)


def palm_geoms(body):
    return {f"{side}_palm": int(body.model.body(f"{side}_hand").geomadr[0]) for side in SIDES}


def lowest_point(body, geom):
    half_size = body.model.geom_size[geom]
    vertical = body.data.geom_xmat[geom].reshape(3, 3)[2] * half_size
    geom_type = body.model.geom_type[geom]
    extent = (np.sum(np.abs(vertical)) if geom_type == mujoco.mjtGeom.mjGEOM_BOX
              else np.linalg.norm(vertical))
    return float(body.data.geom_xpos[geom, 2] - extent)


def set_angles(body, values):
    for name, degrees in values.items():
        joint = body.joints[name]
        angle = np.deg2rad(degrees)
        lower, upper = body.model.jnt_range[joint]
        assert lower <= angle <= upper, (name, degrees)
        body.data.qpos[body.model.jnt_qposadr[joint]] = angle


def four_support_pose(body, palms):
    data = body.data
    mujoco.mju_axisAngle2Quat(data.qpos[3:7], np.array([0., 1., 0.]), np.deg2rad(80))
    set_angles(body, {"neck_pitch": -35})
    for side in SIDES:
        set_angles(body, {f"{side}_hip_pitch": 55, f"{side}_knee": -65,
                          f"{side}_ankle_pitch": -20, f"{side}_elbow": 10})

    def palm_gap(shoulder):
        set_angles(body, {f"{side}_shoulder_pitch": shoulder for side in SIDES})
        mujoco.mj_forward(body.model, data)
        return lowest_point(body, palms["right_palm"]) - lowest_point(body, body.feet["right"])

    # One shared shoulder angle sets the height of both palms.
    low, high = 80., 150.
    assert palm_gap(low) < 0 < palm_gap(high), "the shoulder range does not bracket the floor"
    for _ in range(25):
        median = (low + high) / 2
        if palm_gap(median) < 0:
            low = median
        else:
            high = median
    data.qpos[2] -= lowest_point(body, body.feet["right"]) + .0005
    mujoco.mj_forward(body.model, data)
    return body.angles()


def floor_support(body, support_geoms):
    loads = dict.fromkeys(support_geoms, 0.0)
    by_id = {geom: name for name, geom in support_geoms.items()}
    force = np.zeros(6)
    for index, contact in enumerate(body.data.contact):
        if contact.geom1 == body.floor and contact.geom2 in by_id:
            support = by_id[contact.geom2]
        elif contact.geom2 == body.floor and contact.geom1 in by_id:
            support = by_id[contact.geom1]
        else:
            continue
        mujoco.mj_contactForce(body.model, body.data, index, force)
        loads[support] += float(force[0])
    return loads


def static_preload(body, support_geoms):
    """Diagnostic vertical support allocation at the initial symmetric pose."""
    model, data = body.model, body.data
    by_id = {geom: name for name, geom in support_geoms.items()}
    contacts = {name: [] for name in support_geoms}
    for contact in data.contact:
        if contact.geom1 == body.floor and contact.geom2 in by_id:
            contacts[by_id[contact.geom2]].append(contact.pos.copy())
        elif contact.geom2 == body.floor and contact.geom1 in by_id:
            contacts[by_id[contact.geom1]].append(contact.pos.copy())
    assert all(contacts.values()), "static allocation requires floor contact at each support"
    centers = {name: np.mean(positions, axis=0) for name, positions in contacts.items()}
    front = .5 * (centers["right_palm"][0] + centers["left_palm"][0])
    rear = .5 * (centers["right_sole"][0] + centers["left_sole"][0])
    center = data.subtree_com[model.body("pelvis").id, 0]
    palm_fraction = float((center - rear) / (front - rear))
    assert 0 < palm_fraction < 1, "center of mass lies outside front and rear supports"
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    jacobian = np.zeros((3, model.nv))
    expected_contact = np.zeros(model.nv)
    for name, position in centers.items():
        geom = support_geoms[name]
        mujoco.mj_jac(model, data, jacobian, None, position, int(model.geom_bodyid[geom]))
        fraction = palm_fraction if name.endswith("_palm") else 1 - palm_fraction
        expected_contact += jacobian[2] * (.5 * weight * fraction)
    torque = data.qfrc_bias - data.qfrc_passive - expected_contact
    assert np.max(np.abs(torque[:6])) < 1e-8, torque[:6]
    motor_torque = {name: float(torque[model.jnt_dofadr[joint]]) for name, joint in body.joints.items()}
    limits = {name: model.actuator_ctrlrange[actuator, 1] for name, actuator in body.actuators.items()}
    utilization = {name: abs(value) / limits[name] for name, value in motor_torque.items()}
    peak_joint = max(utilization, key=utilization.get)
    return motor_torque, {"palm_fraction": palm_fraction, "peak_joint": peak_joint,
                          "peak_utilization": float(utilization[peak_joint])}


def extra_floor_contact(body, support_geoms):
    accepted = set(support_geoms.values())
    return any((contact.geom1 == body.floor and contact.geom2 not in accepted)
               or (contact.geom2 == body.floor and contact.geom1 not in accepted)
               for contact in body.data.contact)


def trial(seed, servo, shove, reflected, use_preload=False):
    body = SpatialBody(morphology="toddler")
    model, data = body.model, body.data
    palms = palm_geoms(body)
    support_geoms = {**palms, **{f"{side}_sole": geom for side, geom in body.feet.items()}}
    duration_scale = np.sqrt(data.qpos[2] / abs(model.opt.gravity[2]))
    targets = four_support_pose(body, palms)
    preload, allocation = static_preload(body, support_geoms) if use_preload else ({}, None)
    data.qvel[:] = initial_velocity(body, seed, reflected)
    pelvis = data.body("pelvis")
    start_height = float(data.qpos[2])
    start_up = pelvis.xmat.reshape(3, 3)[:, 2].copy()
    step = model.opt.timestep
    sample_every = round(SAMPLE_INTERVAL / step)
    shove_ticks = range(round(SHOVE_START / step), round(SHOVE_END / step))
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    frames = []
    for tick in range(round(DURATION / step) + 1):
        data.xfrc_applied[pelvis.id, 1] = .15 * shove * weight if tick in shove_ticks else 0
        if servo:
            posture_servo(body, duration_scale, targets, preload)
        if tick % sample_every == 0:
            mujoco.mj_forward(model, data)
            up = pelvis.xmat.reshape(3, 3)[:, 2]
            angle = np.arccos(np.clip(up @ start_up, -1, 1))
            landmarks = points(body)
            frames.append({
                "t": round(data.time, 3),
                "drop": float(start_height - data.qpos[2]),
                "tilt_change": float(angle),
                "extra_floor_contact": extra_floor_contact(body, support_geoms),
                "support": {side: round(load / weight, 5)
                            for side, load in floor_support(body, support_geoms).items()},
                "points": [np.round(landmarks[name], 5).tolist() for name in POINTS],
            })
        if tick < round(DURATION / step):
            body.step()
    settled = [frame for frame in frames if frame["t"] >= .2]
    four_support_fraction = sum(min(frame["support"].values()) > 0 for frame in settled) / len(settled)
    max_drop = max(frame["drop"] for frame in frames)
    max_tilt = max(frame["tilt_change"] for frame in frames)
    only_four_supports = not any(frame["extra_floor_contact"] for frame in frames)
    return {
        "seed": seed, "control": "preloaded pose servo" if use_preload else ("pose servo" if servo else "passive"),
        "shove": shove, "reflected": reflected, "start_targets_rad": targets,
        "allocation": allocation, "only_four_supports": only_four_supports,
        "start_loaded": all(force > 0 for force in frames[0]["support"].values()),
        "four_support_fraction": four_support_fraction, "max_drop": max_drop,
        "max_tilt": max_tilt,
        "held": four_support_fraction >= .80 and max_drop <= .08 and max_tilt <= .45 and only_four_supports,
        "frames": frames,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="write to a fresh JSON path")
    parser.add_argument("--preload", action="store_true", help="test the static-load diagnostic arm")
    args = parser.parse_args()
    runs = [trial(seed, servo, (-1 if reflected else 1) if shove else 0, reflected, args.preload)
            for servo in ((True,) if args.preload else (False, True))
            for seed in SEEDS for reflected in (False, True)
            for shove in (False, True)]
    for run in runs:
        print(run["control"], run["seed"], run["shove"], run["reflected"], run["start_loaded"],
              round(run["four_support_fraction"], 3), round(run["max_drop"], 3),
              round(run["max_tilt"], 3), run["only_four_supports"], run["held"], run["allocation"])
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"points": POINTS, "runs": runs}, file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
