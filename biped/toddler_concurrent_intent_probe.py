"""Screen a motor-derived pressure expectation during a concurrent perturbation."""
import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np

from toddler_intent_cue_probe import CALIBRATION, MARGIN, simulate
from toddler_touch_probe import build_body


HOLDOUT = (613, 727, 809)
PLAN_ANGLE = 4
AMPS = (-.10, -.05, .05, .10)
SHOVE = (.60, .70)
LAGS = (1, 2, 3)
VIEWS = ("residual", "pressure", "motor", "raw_pressure")


def signals(run):
    frames = run["frames"]
    time = np.array([frame["t"] for frame in frames])
    baseline = (time >= .36) & (time <= .44)

    def changes(key):
        x = np.array([frame[key] for frame in frames])
        return x - x[baseline].mean(axis=0)

    selection = (time >= .50) & (time <= .90)
    motor = changes("motor")
    ticks = np.flatnonzero(selection)
    history = np.concatenate([motor[ticks - lag] for lag in LAGS], axis=-1)
    return time[selection], changes("pressure")[selection], motor[selection], history


def fit(nominal):
    observations = [signals(run) for run in nominal]
    pressure = np.concatenate([sample[1] for sample in observations])
    history = np.concatenate([sample[3] for sample in observations])

    def ridge(x, y):
        return np.linalg.solve(x.T @ x + .001 * np.eye(x.shape[1]), x.T @ y)

    coefficients = ridge(history, pressure[:, :2]), ridge(np.abs(history), pressure[:, 2:])
    values = [readouts(run, coefficients)[1] for run in nominal]
    thresholds = {view: float(max(scores[view].max() for scores in values) + .01)
                  for view in VIEWS[:-1]}
    thresholds["raw_pressure"] = .02
    return coefficients, thresholds


def readouts(run, coefficients):
    time, pressure, motor, history = signals(run)
    signed, total = coefficients
    expected = np.concatenate((history @ signed, np.abs(history) @ total), axis=-1)
    residual = pressure - expected

    def amplitude(x):
        return np.max(np.abs(x), axis=-1)

    values = {"residual": amplitude(residual), "pressure": amplitude(pressure),
              "motor": amplitude(motor), "raw_pressure": amplitude(pressure)}
    return time, values, expected, residual


def physical(run, nominal):
    time = np.array([frame["t"] for frame in run["frames"]])
    pelvis = np.array([frame["pelvis_y"] for frame in run["frames"]])
    nominal_pelvis = np.array([frame["pelvis_y"] for frame in nominal["frames"]])
    baseline = pelvis[(time >= .36) & (time <= .44)].mean()
    contact = np.array([not frame["all_loaded"] or frame["extra_contact"]
                        for frame in run["frames"]])
    eligible = time >= SHOVE[0]
    drift = np.abs(pelvis - baseline) >= .015
    deadline = time[eligible & (contact | drift)]
    return {
        "deadline": float(deadline[0]) if len(deadline) else None,
        "contact_impairment": bool(np.any(contact & eligible)),
        "peak_matched_pelvis_displacement_mm": float(
            1000 * np.max(np.abs(pelvis[eligible] - nominal_pelvis[eligible]))),
    }


def score(run, nominal, coefficients, thresholds):
    time, readout, expected, residual = readouts(run, coefficients)
    diagnostics = physical(run, nominal)
    cues = {}
    in_event = time >= SHOVE[0]
    for view, signal in readout.items():
        hits = signal >= thresholds[view]
        detections = time[in_event & hits]
        detected = float(detections[0]) if len(detections) else None
        deadline = diagnostics["deadline"]
        cues[view] = {
            "first_crossing": float(time[hits][0]) if hits.any() else None,
            "in_event_crossing": detected,
            "max_event": float(signal[in_event].max()),
            "before_impairment": (detected is not None and
                                  detected + .01999 <= deadline) if deadline is not None else None,
        }
    return {
        **diagnostics, "pre_shove_motor_present": bool(np.any(readout["motor"][~in_event] >= .01)),
        "detectors": cues, "prediction": expected.tolist(), "residual": residual.tolist(),
    }


def summarize(runs):
    results = []
    for plan, magnitude in product((False, True), (0., .05, .10)):
        selected = [run["scores"] for run in runs
                    if bool(run["plan_deg"]) == plan and abs(run["shove_bw"]) == magnitude]
        row = {"planned": plan, "shove_bw": magnitude, "runs": len(selected),
               "motor_present": sum(run["pre_shove_motor_present"] for run in selected),
               "impairments": sum(run["deadline"] is not None for run in selected),
               "contact_impairments": sum(run["contact_impairment"] for run in selected),
               "matched_displacement_mm": np.round(np.percentile(
                   [run["peak_matched_pelvis_displacement_mm"] for run in selected],
                   [0, 50, 100]), 3).tolist()}
        for view in VIEWS:
            detections = [run["detectors"][view] for run in selected]
            row[view] = {
                "any_crossing": sum(event["first_crossing"] is not None for event in detections),
                "in_event": sum(event["in_event_crossing"] is not None for event in detections),
                "early": sum(event["before_impairment"] is True for event in detections),
                "event_peak_median": round(float(np.median(
                    [event["max_event"] for event in detections])), 4),
            }
        results.append(row)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    parameters, vertical = json.loads(MARGIN.read_text(encoding="utf-8"))["selected"]
    body = build_body(touch=True)
    preload = vertical["vertical"]["torque_nm"]

    def run(seed, side, planned, shove):
        return simulate(body, parameters, preload, seed, side, plan=PLAN_ANGLE if planned else 0,
                        shove=shove, shove_window=SHOVE)

    calibration = [run(seed, side, planned, 0.)
                   for seed, side, planned in product(CALIBRATION, (False, True), (False, True))]
    coefficients, thresholds = fit(calibration)
    print("nominal thresholds", thresholds, flush=True)
    holdout = []
    for seed, side, planned in product(HOLDOUT, (False, True), (False, True)):
        nominal = run(seed, side, planned, 0.)
        for capture in [nominal] + [run(seed, side, planned, shove) for shove in AMPS]:
            capture["scores"] = score(capture, nominal, coefficients, thresholds)
            holdout.append(capture)
    summary = summarize(holdout)
    for row in summary:
        print(row, flush=True)
    result = {"thresholds": thresholds, "lags": LAGS, "shove_window": SHOVE,
              "coefficients": [item.tolist() for item in coefficients],
              "summary": summary, "calibration": calibration, "holdout": holdout}
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


if __name__ == "__main__":
    main()
