"""Compare locally sensed pressure during a planned shift and a lateral shove."""
import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from toddler_kneel_probe import floor_contacts, kneel_pose, register
from toddler_palm_lift_probe import ramp
from toddler_pressure_brace_probe import pressure_join
from toddler_stance_probe import SAMPLE_INTERVAL, SHOVE_END, SHOVE_START, initial_velocity, posture_servo
from toddler_touch import SupportTouch, support_groups
from toddler_touch_probe import build_body


ROOT = Path(__file__).resolve().parents[1]
MARGIN = ROOT / "biped" / "results" / "toddler_kneel_margin_20261212.json"
CALIBRATION = (11, 29)
HOLDOUT = (307, 401, 509)
PLAN_ANGLES = (4, 8, 12)
SHOVE_STRENGTHS = (.02, .05)
ROLLS = ("spine_lower_roll", "spine_upper_roll")
PRESSURE_TRIGGER = .02
COLLISION = .035
MOTOR_TRIGGER = .01
GYRO_TRIGGER = .08


def simulate(body, parameters, preload, seed, reflected, *, plan=0, shove=0.,
             shove_window=(SHOVE_START, SHOVE_END)):
    model, data = body.model, body.data
    assert kneel_pose(body, parameters)
    targets = body.angles()
    initial_roll = [targets[name] for name in ROLLS]
    motors = [body.actuators[name] for name in ROLLS]
    capacities = model.actuator_ctrlrange[motors, 1]
    data.qvel[:] = initial_velocity(body, seed, reflected)
    reader = SupportTouch(model)
    mapping = register(body)
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    leg_time = np.sqrt(model.qpos0[2] / abs(model.opt.gravity[2]))
    pelvis = data.body("pelvis")
    direction = -1 if reflected else 1
    step = model.opt.timestep
    every = round(SAMPLE_INTERVAL / step)
    end = round(1.2 / step)
    frames = []
    for tick in range(end + 1):
        time = tick * step
        phase = ramp(time, .50, .68) - ramp(time, .68, .95)
        for name, angle in zip(ROLLS, initial_roll):
            targets[name] = angle + np.deg2rad(plan * direction * phase)
        data.xfrc_applied[pelvis.id, 1] = (shove * weight * direction
                                           if shove_window[0] <= time < shove_window[1] else 0.)
        posture_servo(body, leg_time, targets, preload)
        if tick % every == 0:
            mujoco.mj_forward(model, data)
            groups = support_groups(reader.read(data))
            pressure = [value / weight for value in pressure_join(groups)]
            pressure += [(groups[f"left_{region}"] + groups[f"right_{region}"]) / weight
                         for region in ("palm", "rear")]
            _, extras = floor_contacts(body, mapping)
            frames.append({
                "t": round(time, 3), "pressure": pressure,
                "motor": (data.ctrl[motors] / capacities).tolist(),
                "gyro": body.vestibular()["gyro"][[0, 2]].tolist(),
                "all_loaded": min(groups.values()) >= .01 * weight,
                "extra_contact": bool(extras),
                "pelvis_y": float(pelvis.xpos[1]),
            })
        if tick < end:
            body.step()
    return {"seed": seed, "reflected": reflected, "plan_deg": plan, "shove_bw": shove,
            "frames": frames, "cue": extract(frames)}


def extract(frames):
    def series(key):
        return np.array([frame[key] for frame in frames])

    time = series("t")
    baseline = (time >= .36) & (time <= .44)

    def changes(key):
        values = series(key)
        return values - values[baseline].mean(axis=0)

    pressure = changes("pressure")
    pressure_large = np.max(np.abs(pressure), axis=1) >= PRESSURE_TRIGGER
    eligible = (time >= .46) & (time <= 1.14)
    events = np.flatnonzero(eligible[:-1] & pressure_large[:-1] & pressure_large[1:])
    if not len(events):
        return {"detected": False}
    onset = int(events[0])
    unsafe = (np.abs(changes("pelvis_y")) >= .015) | series("extra_contact") | ~series("all_loaded")
    deadline = np.flatnonzero(eligible & unsafe)

    def cue(key, threshold):
        activated = np.max(np.abs(changes(key)), axis=1) >= threshold
        edges = np.flatnonzero(eligible & activated)
        if not len(edges):
            return {"onset": None, "lead_ticks": None, "actionable": False}
        start = int(edges[0])
        return {"onset": float(time[start]), "lead_ticks": onset - start,
                "actionable": bool(start < onset and (not len(deadline) or start < deadline[0]))}

    return {
        "detected": True, "pressure_onset": float(time[onset]),
        "pressure_available": float(time[onset + 3]),
        "pressure_summary": pressure[onset:onset + 4].mean(axis=0).tolist(),
        "deadline": float(time[deadline[0]]) if len(deadline) else None,
        "motor": cue("motor", MOTOR_TRIGGER), "gyro": cue("gyro", GYRO_TRIGGER),
    }


def pressure_distance(first, second):
    return float(np.max(np.abs(np.array(first["pressure_summary"]) - second["pressure_summary"])))


def select(calibration):
    candidates = []
    for plan, shove in product(PLAN_ANGLES, (-.05, -.02, .02, .05)):
        pairs = [(calibration[seed, side, plan, 0.], calibration[seed, side, 0, shove])
                 for seed, side in product(CALIBRATION, (False, True))]
        if all(a["cue"]["detected"] and b["cue"]["detected"] for a, b in pairs):
            distances = [pressure_distance(a["cue"], b["cue"]) for a, b in pairs]
            candidates.append({"plan_deg": plan, "shove_bw": shove,
                               "calibration_distance": float(np.median(distances))})
    if not candidates:
        raise RuntimeError("No calibration condition had a detectable pressure cue in all starts")
    return min(candidates, key=lambda row: row["calibration_distance"]), candidates


def decoded(query, references):
    if not query["detected"]:
        return {}
    predictions = {}
    for labels in ((), ("motor",), ("gyro",), ("motor", "gyro")):
        def distance(reference):
            cue = reference["cue"]
            return pressure_distance(query, cue) + COLLISION * sum(
                query[name]["actionable"] != cue[name]["actionable"] for name in labels
            )
        closest = min(references, key=distance)
        predictions["pressure" + "".join(f"+{name}" for name in labels)] = bool(closest["plan_deg"])
    return predictions


def report(holdout, references):
    scores = []
    for index in range(0, len(holdout), 3):
        plan, shove, quiet = holdout[index:index + 3]
        plan_cue, shove_cue = plan["cue"], shove["cue"]
        distance = (pressure_distance(plan_cue, shove_cue)
                    if plan_cue["detected"] and shove_cue["detected"] else None)
        scores.append({
            "seed": plan["seed"], "reflected": plan["reflected"],
            "distance_bw": distance, "collision": distance is not None and distance <= COLLISION,
            "plan": plan_cue, "shove": shove_cue, "quiet": quiet["cue"],
            "decodes": {"plan": decoded(plan_cue, references), "shove": decoded(shove_cue, references)},
        })
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--margin", type=Path, default=MARGIN)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    parameters, vertical = json.loads(args.margin.read_text(encoding="utf-8"))["selected"]
    body = build_body(touch=True)
    preload = vertical["vertical"]["torque_nm"]

    def run(seed, side, plan, shove):
        return simulate(body, parameters, preload, seed, side, plan=plan, shove=shove)

    settings = [(p, 0.) for p in PLAN_ANGLES] + [
        (0, f * sign) for f, sign in product(SHOVE_STRENGTHS, (-1, 1))
    ]
    calibration = {(seed, side, p, s): run(seed, side, p, s)
                   for seed, side, (p, s) in product(CALIBRATION, (False, True), settings)}
    selection, candidates = select(calibration)
    print("calibration", selection, flush=True)
    plan, shove = selection["plan_deg"], selection["shove_bw"]
    matched_settings = ((plan, 0.), (0, shove), (0, 0.))
    references = [calibration[seed, side, p, s]
                  for seed, side, (p, s) in product(CALIBRATION, (False, True), matched_settings[:2])]
    holdout = [run(seed, side, p, s)
               for seed, side, (p, s) in product(HOLDOUT, (False, True), matched_settings)]
    scores = report(holdout, references)
    for row in scores:
        print(row, flush=True)
    result = {"selection": selection, "candidates": candidates, "scores": scores,
              "reference": references, "holdout": holdout}
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


if __name__ == "__main__":
    main()
