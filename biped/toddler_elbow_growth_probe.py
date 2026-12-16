"""Isolated toddler elbows with continuous local mass change and live tuning."""

import argparse
from collections import deque
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import mujoco
import numpy as np

from toddler_body import toddler_xml


SIDES = ("right", "left")
ELBOWS = tuple(f"{side}_elbow" for side in SIDES)
SEEDS = (11, 29, 47)
GROWTH_START = 3.0
GROWTH_END = 7.0
DURATION = 10.0
MASS_MULTIPLIER = 1.8
MASS_UPDATE_INTERVAL = .1
VELOCITY_SCALE = .05


def elbow_model():
    root = ET.fromstring(toddler_xml())
    for body in root.iter("body"):
        for joint in list(body.findall("joint")) + list(body.findall("freejoint")):
            if joint.get("name") not in ELBOWS:
                body.remove(joint)
    actuators = root.find("actuator")
    for motor in list(actuators):
        if motor.get("joint") not in ELBOWS:
            actuators.remove(motor)
    model = mujoco.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    model.opt.gravity[:] = 0
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT
    assert model.nq == model.nv == model.nu == len(SIDES)
    return model


def resize(model, data, scratch, bodies, mass, inertia, multiplier):
    preserved = data.qpos.copy(), data.qvel.copy(), data.ctrl.copy(), data.time
    model.body_mass[bodies] = mass * multiplier
    model.body_inertia[bodies] = inertia * multiplier
    mujoco.mj_setConst(model, scratch)
    mujoco.mj_forward(model, data)
    for before, after in zip(preserved, (data.qpos, data.qvel, data.ctrl, data.time)):
        np.testing.assert_array_equal(before, after)


def moving_bodies(model, side):
    return [model.body(f"{side}_forearm").id, model.body(f"{side}_hand").id]


def alias_probe(side):
    model = elbow_model()
    data = mujoco.MjData(model)
    scratch = mujoco.MjData(model)
    elbow = model.joint(f"{side}_elbow")
    address = elbow.dofadr[0]
    actuator = model.actuator(f"drive_{side}_elbow").id
    bodies = moving_bodies(model, side)
    data.qpos[:] = .9
    data.qvel[:] = 0
    data.ctrl[actuator] = .15 * model.actuator_ctrlrange[actuator, 1]
    mujoco.mj_forward(model, data)
    initial = float(data.qacc[address])
    resize(model, data, scratch, bodies, model.body_mass[bodies], model.body_inertia[bodies],
           MASS_MULTIPLIER)
    return {"side": side, "initial_acceleration": initial, "heavier_acceleration": float(data.qacc[address])}


class LocalCalibration:
    """Estimate a two-term acceleration model from the last applied torque and movement."""

    def __init__(self, step):
        self.rate = np.array([150., -10.])
        self.covariance = 100. * np.eye(2)
        self.forget = np.exp(-step / .45)

    def action(self, velocity, requested_acceleration, limit):
        efficacy, damping = self.rate
        torque = (requested_acceleration - damping * VELOCITY_SCALE * velocity) / max(efficacy, 30)
        return float(np.clip(torque, -limit, limit))

    def observe(self, torque, velocity, acceleration):
        features = np.array([torque, VELOCITY_SCALE * velocity])
        covariance_features = self.covariance @ features
        gain = covariance_features / (self.forget + features @ covariance_features)
        self.rate += gain * (acceleration - features @ self.rate)
        self.covariance = (self.covariance - np.outer(gain, covariance_features)) / self.forget


def reference(time):
    frequency = 2 * np.pi * 1.15
    phase = time * frequency
    position = .9 + .32 * np.sin(phase)
    velocity = .32 * frequency * np.cos(phase)
    acceleration = -.32 * frequency**2 * np.sin(phase)
    return position, velocity, acceleration


def plant_response(model, data, dof, actuator):
    """Fixture-only step response to unit torque and unit initial velocity."""
    response = []
    for torque, speed in ((1., 0.), (0., 1.)):
        mujoco.mj_resetData(model, data)
        data.qpos[:] = .9
        data.qvel[dof] = speed
        data.ctrl[actuator] = torque
        mujoco.mj_step(model, data)
        response.append(float((data.qvel[dof] - speed) / model.opt.timestep))
    return response


def matched_opposition(side):
    """Find the temporary force that makes the light arm respond like the growing arm."""
    model = elbow_model()
    data = mujoco.MjData(model)
    scratch = mujoco.MjData(model)
    dof = model.joint(f"{side}_elbow").dofadr[0]
    actuator = model.actuator(f"drive_{side}_elbow").id
    natural_torque, natural_speed = plant_response(model, data, dof, actuator)
    bodies = moving_bodies(model, side)
    original_mass = model.body_mass[bodies].copy()
    original_inertia = model.body_inertia[bodies].copy()
    responses = []
    update_count = round((GROWTH_END - GROWTH_START) / MASS_UPDATE_INTERVAL)
    for index in range(update_count + 1):
        size = 1 + (MASS_MULTIPLIER - 1) * index / update_count
        resize(model, data, scratch, bodies, original_mass, original_inertia, size)
        heavier_torque, heavier_speed = plant_response(model, data, dof, actuator)
        responses.append((heavier_torque / natural_torque - 1,
                          (heavier_speed - natural_speed) / natural_torque))
    return responses


def trial(seed, changed_side, condition, load_lag_steps=1):
    model = elbow_model()
    data, scratch = mujoco.MjData(model), mujoco.MjData(model)
    step = model.opt.timestep
    elbows = [model.joint(name).dofadr[0] for name in ELBOWS]
    actuators = [model.actuator(f"drive_{name}").id for name in ELBOWS]
    torque_limits = model.actuator_ctrlrange[actuators, 1]
    local = [LocalCalibration(step) for _ in ELBOWS]
    grow = condition in ("frozen", "tuned")
    resistance = condition.startswith("opposed_")
    opposition_response = matched_opposition(changed_side) if resistance else None
    compensate = condition == "opposed_compensated"
    pending = deque(maxlen=load_lag_steps)
    changed_index = SIDES.index(changed_side)
    bodies = moving_bodies(model, changed_side)
    original_mass = model.body_mass[bodies].copy()
    original_inertia = model.body_inertia[bodies].copy()
    rng = np.random.default_rng(seed)
    initial_velocity = reference(0)[1] + rng.normal(0, .03, size=len(SIDES))
    data.qpos[elbows] = reference(0)[0]
    data.qvel[elbows] = initial_velocity if changed_side == "right" else initial_velocity[::-1]
    mujoco.mj_forward(model, data)
    squared_errors = {"before": [], "during": [], "after": []}
    early_after = []
    mass_update_period = round(MASS_UPDATE_INTERVAL / step)
    growth_tick = round(GROWTH_START / step)
    end_tick = round(GROWTH_END / step)
    multiplier = 1.
    frames = []
    for tick in range(round(DURATION / step)):
        time = tick * step
        position, velocity, acceleration = reference(time)
        angles, speeds = data.qpos[elbows], data.qvel[elbows]
        if grow and GROWTH_START < time <= GROWTH_END and tick % mass_update_period == 0:
            fraction = (time - GROWTH_START) / (GROWTH_END - GROWTH_START)
            multiplier = 1 + (MASS_MULTIPLIER - 1) * fraction
            resize(model, data, scratch, bodies, original_mass, original_inertia, multiplier)
        target = acceleration + 80 * (position - angles) + 10 * (velocity - speeds)
        commands = [calibration.action(speed, requested, limit) for calibration, speed, requested, limit
                    in zip(local, speeds, target, torque_limits)]
        if compensate and len(pending) == load_lag_steps:
            delivered_load = pending[0][3]
            commands = np.clip(np.asarray(commands) - delivered_load, -torque_limits, torque_limits)
        data.ctrl[actuators] = commands
        external = np.zeros(len(SIDES))
        if resistance and growth_tick < tick < end_tick:
            response_index = (tick - growth_tick) // mass_update_period
            torque_term, speed_term = opposition_response[response_index]
            external[changed_index] = torque_term * commands[changed_index] + speed_term * speeds[changed_index]
        data.qfrc_applied[elbows] = external
        squared_error = np.square(position - angles)
        window = "before" if time < GROWTH_START else "during" if time < GROWTH_END else "after"
        if time >= GROWTH_START - 1:
            squared_errors[window].append(squared_error)
        if GROWTH_END <= time < GROWTH_END + .5:
            early_after.append(squared_error)
        if tick % 25 == 0:
            frames.append({
                "t": time, "target": position, "mass_multiplier": multiplier,
                "angle": dict(zip(SIDES, angles.tolist())),
                "calibration": dict(zip(SIDES, [calibration.rate.tolist() for calibration in local])),
                "applied_opposition": dict(zip(SIDES, external.tolist())),
            })
        mujoco.mj_step(model, data)
        if condition != "frozen" or time < GROWTH_START:
            measured_acceleration = (data.qvel[elbows] - speeds) / step
            sample = (commands, speeds, measured_acceleration, external)
            if compensate:
                pending.append(sample)
                if len(pending) != load_lag_steps:
                    continue
                sample = pending[0]
            applied, measured_speeds, measured_change, signed_load = sample
            observed_torque = applied
            if compensate or condition == "opposed_aware":
                observed_torque = np.asarray(applied) + signed_load
            for calibration, torque, speed, measured in zip(local, observed_torque, measured_speeds, measured_change):
                calibration.observe(torque, speed, measured)
    rmse = {window: dict(zip(SIDES, np.sqrt(np.mean(errors, axis=0)).tolist()))
            for window, errors in squared_errors.items()}
    release_rmse = dict(zip(SIDES, np.sqrt(np.mean(early_after, axis=0)).tolist()))
    return {"seed": seed, "changed_side": changed_side, "condition": condition,
            "load_lag_ms": round(1000 * step * load_lag_steps) if compensate else None,
            "rmse_rad": rmse, "early_after_rmse_rad": release_rmse, "frames": frames}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="write results to a fresh JSON path")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--resistance", action="store_true", help="compare physical mass with matched temporary resistance")
    mode.add_argument("--compensate", action="store_true", help="send the measured opposition to the next motor command")
    mode.add_argument("--latency", action="store_true", help="measure compensated movement across force delivery delays")
    args = parser.parse_args()
    aliases = [alias_probe(side) for side in SIDES]
    conditions = ("unchanged", "frozen", "tuned")
    if args.resistance:
        conditions = ("tuned", "opposed_blind", "opposed_aware")
    elif args.compensate:
        conditions = ("unchanged", "opposed_aware", "opposed_compensated")
    if args.latency:
        runs = [trial(seed, side, "opposed_compensated", load_lag_steps=lag)
                for seed in SEEDS for side in SIDES for lag in (1, 5, 10, 20, 40)]
    else:
        runs = [trial(seed, side, condition) for seed in SEEDS for side in SIDES for condition in conditions]
    for result in aliases:
        print(result)
    for run in runs:
        print(run["seed"], run["changed_side"], run["condition"], run["load_lag_ms"], run["rmse_rad"]["after"],
              run["early_after_rmse_rad"])
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"alias": aliases, "runs": runs}, file, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    main()
