"""Check the spatial human anatomy and export supported MuJoCo pose sweeps."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from spatial_body import JOINTS, SpatialBody


SIDES = ("right", "left")
SEEDS = (11, 29, 47)
REFLECT = np.array([1., -1., 1.])
TRUNK = ("pelvis", "abdomen", "chest", "neck_base", "head")
LIMB = ("thigh", "shin", "foot", "heel", "toe", "upper_arm", "forearm", "hand", "fingertips")
POINTS = TRUNK + tuple(f"{side}_{point}" for side in SIDES for point in LIMB)
POSES = {
    "Hip hinge": (48, {"right_hip_pitch": 48, "left_hip_pitch": 48,
                       "right_shoulder_pitch": 40, "left_shoulder_pitch": 40}),
    "Hip and knee flexion": (0, {"right_hip_pitch": 72, "right_knee": -38}),
    "Elbow flexion": (0, {"right_elbow": 120, "left_elbow": 95}),
    "Spine rotation": (0, {"spine_lower_yaw": 12, "spine_upper_yaw": 24, "neck_yaw": -15}),
}


def points(body):
    landmarks = {}
    for name in POINTS:
        body_id = mujoco.mj_name2id(body.model, mujoco.mjtObj.mjOBJ_BODY, name)
        landmarks[name] = (body.data.xpos[body_id] if body_id >= 0 else body.data.site(name).xpos).copy()
    return landmarks


def pose(body, changes, pelvis_pitch=0):
    mujoco.mj_resetData(body.model, body.data)
    if pelvis_pitch:
        mujoco.mju_axisAngle2Quat(body.data.qpos[3:7], np.array([0., 1., 0.]),
                                 np.deg2rad(pelvis_pitch))
    for name, degrees in changes.items():
        joint = body.joints[name]
        radians = np.deg2rad(degrees)
        lo, hi = body.model.jnt_range[joint]
        assert lo - 1e-12 <= radians <= hi + 1e-12, (name, degrees)
        body.data.qpos[body.model.jnt_qposadr[joint]] = radians
    mujoco.mj_forward(body.model, body.data)
    return points(body)


def opposite(name):
    for side, other in (("right_", "left_"), ("left_", "right_")):
        if name.startswith(side):
            return other + name[len(side):]
    return name


def check_geometry(body):
    neutral = pose(body, {})
    assert tuple(SpatialBody().joints) == tuple(JOINTS)
    assert set(JOINTS) <= body.joints.keys()
    assert len(body.joints) == len(body.actuators) == 29
    assert abs(body.model.body_mass.sum() - 70.) < 1e-10
    crown = neutral["head"][2] + body.model.geom_size[body.model.body_geomadr[body.model.body("head").id], 2]
    assert abs(crown - 1.75) < 1e-10
    assert body.contacts() == {"right": True, "left": True}
    np.testing.assert_allclose([neutral[name][2] for name in ("pelvis", "abdomen", "chest", "head")],
                               [.9275, .9925, 1.1725, 1.6275])
    for side in SIDES:
        thigh, knee, elbow, wrist = (f"{side}_{x}" for x in ("thigh", "shin", "forearm", "hand"))
        np.testing.assert_allclose([neutral[name][2] for name in (thigh, knee, f"{side}_foot", f"{side}_upper_arm")],
                                   [.9275, .49875, .06825, 1.4315])
        for suffix, bounds in (("hip_pitch", (-25, 120)), ("hip_roll", (-25, 45)),
                               ("hip_yaw", (-40, 45)), ("elbow", (0, 150))):
            joint = body.joints[f"{side}_{suffix}"]
            np.testing.assert_allclose(np.rad2deg(body.model.jnt_range[joint]), bounds)
        flex = pose(body, {f"{side}_hip_pitch": 60, f"{side}_elbow": 90})
        assert flex[knee][0] > neutral[knee][0]
        np.testing.assert_allclose(np.linalg.norm(flex[knee] - flex[thigh]), .42875)
        np.testing.assert_allclose(flex[elbow], neutral[elbow])
        np.testing.assert_allclose(flex[wrist] - flex[elbow], [.2555, 0, 0], atol=1e-12)
        assert body.model.body_jntnum[body.model.body(elbow).id] == 1

    changes = {"right_hip_pitch": 36, "right_hip_roll": 17, "right_elbow": 80,
               "right_shoulder_yaw": 20, "spine_lower_yaw": 11, "spine_upper_roll": 8}
    original = pose(body, changes)
    # Sagittal flexion and side-relative limb commands keep their signs across the join.
    # World-frame spine roll and yaw change sign.
    swapped = {opposite(name): angle if name.startswith(("right_", "left_")) else -angle
               for name, angle in changes.items()}
    mirror_error = 0.
    mirrored = pose(body, swapped)
    for name in POINTS:
        reflected = original[name] * REFLECT
        np.testing.assert_array_equal(original[name], reflected * REFLECT)
        mirror_error = max(mirror_error, np.max(np.abs(reflected - mirrored[opposite(name)])))
    assert mirror_error < 1e-12
    return float(mirror_error)


def check_actuators(body):
    model = body.model
    dofs = {name: model.jnt_dofadr[joint] for name, joint in body.joints.items()}
    for name, actuator in body.actuators.items():
        assert model.actuator(actuator).name == f"drive_{name}"
        assert model.actuator_trnid[actuator, 0] == body.joints[name]
        joint = body.joints[name]
        assert model.jnt_type[joint] == mujoco.mjtJoint.mjJNT_HINGE
        assert model.jnt_limited[joint] and model.actuator_ctrllimited[actuator]
        lo, hi = model.jnt_range[joint]
        assert lo <= 0 <= hi and lo < hi
    gravity = model.opt.gravity.copy()
    model.opt.gravity[:] = 0
    try:
        for seed in SEEDS:
            velocities = np.random.default_rng(seed).normal(0, .002, model.nv)
            for name, actuator in body.actuators.items():
                dof = dofs[name]
                traces = []
                for torque in (0., 5.):
                    mujoco.mj_resetData(model, body.data)
                    body.data.qpos[2] += .8
                    body.data.qvel[:] = velocities
                    body.drive({name: torque})
                    mujoco.mj_forward(model, body.data)
                    assert body.data.actuator_force[actuator] == torque
                    assert body.data.qfrc_actuator[dof] == torque
                    body.step()
                    traces.append(body.velocities()[name])
                assert traces[1] > traces[0], (seed, name, traces)
        for name, dof in dofs.items():
            mujoco.mj_resetData(model, body.data)
            body.data.qpos[2] += .8
            body.data.qfrc_applied[dof] = -2.
            mujoco.mj_forward(model, body.data)
            assert body.data.qfrc_applied[dof] + body.data.qfrc_constraint[dof] == -2., name
    finally:
        model.opt.gravity[:] = gravity
        mujoco.mj_resetData(model, body.data)
        mujoco.mj_forward(model, body.data)


def replay(body):
    motions = {}
    for name, (pitch, targets) in POSES.items():
        frames = []
        for amount in np.linspace(0, 1, 25):
            sampled = pose(body, {joint: limit * amount for joint, limit in targets.items()}, pitch * amount)
            frames.append([np.round(sampled[point], 5).tolist() for point in POINTS])
        motions[name] = frames
    return {"points": POINTS, "motions": motions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="write the pose replay to a fresh path")
    args = parser.parse_args()
    body = SpatialBody(morphology="human")
    mirror_error = check_geometry(body)
    check_actuators(body)
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(replay(body), stream, separators=(",", ":"), allow_nan=False)
            stream.write("\n")
    print(f"70 kg, 1.75 m, 29 joints, both soles, {len(SEEDS)*len(body.actuators)} positive torque checks, "
          f"mirror position error {mirror_error:.3g} m")


if __name__ == "__main__":
    main()
