"""Screen quiet toddler stance and mirrored lateral shoves in the live body."""

import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, opposite, points
from spatial_body import SpatialBody


SEEDS = (11, 29, 47)
SHOVE_START = 0.5
SHOVE_END = 0.6
DURATION = 3.0
SAMPLE_INTERVAL = 0.02


def initial_velocity(body, seed, reflected):
    source = np.random.default_rng(seed).normal(0, .005, body.model.nv)
    if not reflected:
        return source
    velocity = source.copy()
    velocity[:6] *= [1, -1, 1, -1, 1, -1]
    for name, joint in body.joints.items():
        dof = body.model.jnt_dofadr[joint]
        source_dof = body.model.jnt_dofadr[body.joints[opposite(name)]]
        reverse = opposite(name) == name and name.endswith(("_roll", "_yaw"))
        velocity[dof] = (-1 if reverse else 1) * source[source_dof]
    return velocity


def foot_load(body):
    """Diagnostic floor normal force per foot, in newtons."""
    loads = {side: 0.0 for side in body.feet}
    sides = {geom: side for side, geom in body.feet.items()}
    force = np.zeros(6)
    for index, contact in enumerate(body.data.contact):
        if contact.geom1 == body.floor and contact.geom2 in sides:
            side = sides[contact.geom2]
        elif contact.geom2 == body.floor and contact.geom1 in sides:
            side = sides[contact.geom1]
        else:
            continue
        mujoco.mj_contactForce(body.model, body.data, index, force)
        loads[side] += float(force[0])
    return loads


def snapshot(body, weight):
    landmarks = points(body)
    loads = foot_load(body)
    return {
        "t": round(body.data.time, 3),
        "support": {side: round(load / weight, 5) for side, load in loads.items()},
        "points": [np.round(landmarks[name], 5).tolist() for name in POINTS],
    }


def posture_servo(body, duration_scale, targets, preload):
    angles, speeds = body.angles(), body.velocities()
    body.drive({
        name: float(np.clip(
            (1.5 * (targets[name] - angles[name]) - .3 * duration_scale * speeds[name])
            * body.model.actuator_ctrlrange[actuator, 1] + preload.get(name, 0),
            *body.model.actuator_ctrlrange[actuator]))
        for name, actuator in body.actuators.items()
    })


def trial(seed, servo, shove, reflected):
    body = SpatialBody(morphology="toddler")
    model, data = body.model, body.data
    data.qvel[:] = initial_velocity(body, seed, reflected)
    gravity = abs(model.opt.gravity[2])
    weight = float(model.body_mass.sum() * gravity)
    duration_scale = np.sqrt(data.qpos[2] / gravity)
    pelvis = model.body("pelvis").id
    step = model.opt.timestep
    sample_every = round(SAMPLE_INTERVAL / step)
    shove_ticks = range(round(SHOVE_START / step), round(SHOVE_END / step))
    targets = body.angles()
    frames = []
    for tick in range(round(DURATION / step) + 1):
        data.xfrc_applied[pelvis, 1] = shove * .15 * weight if tick in shove_ticks else 0
        if servo:
            posture_servo(body, duration_scale, targets, {})
        if tick % sample_every == 0:
            mujoco.mj_forward(model, data)
            frames.append(snapshot(body, weight))
        if body.fallen() or tick == round(DURATION / step):
            break
        body.step()
    return {
        "seed": seed, "control": "neutral servo" if servo else "passive",
        "shove": shove, "reflected": reflected, "fell": body.fallen(),
        "duration": round(data.time, 3), "frames": frames,
    }


def support_change(shoved, quiet):
    def imbalance(run):
        return {frame["t"]: frame["support"]["left"] - frame["support"]["right"]
                for frame in run["frames"]}

    baseline = imbalance(quiet)
    for time, imbalance_value in imbalance(shoved).items():
        if SHOVE_START <= time < SHOVE_END and time in baseline:
            change = imbalance_value - baseline[time]
            if abs(change) >= .02:
                return {"time": time, "change": round(change, 5)}
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="write to a fresh JSON path")
    args = parser.parse_args()
    runs = []
    for servo in (False, True):
        for seed in SEEDS:
            for reflected in (False, True):
                quiet = trial(seed, servo, 0, reflected)
                shoved = trial(seed, servo, -1 if reflected else 1, reflected)
                shoved["support_change"] = support_change(shoved, quiet)
                runs.extend((quiet, shoved))
    for run in runs:
        print(run["control"], run["seed"], run["shove"], run["reflected"],
              run["duration"], run["fell"], run.get("support_change"))
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"points": POINTS, "runs": runs}, file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
