"""Open-loop ankle pulses and a yoked, matched-error replay."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from spatial_body import SpatialBody


SEEDS = (11, 29, 47)
JOINTS = ("right_ankle_roll", "left_ankle_roll")
LEAD = 10
TICKS = LEAD + 20
ATOL = 1e-8
# Multipliers for motor torque, external torque, and the one-time velocity kick.
FIXTURES = {
    "free": (1, 0, 0),
    "blocked": (1, -1, 0),
    "assistance": (1, 1, 0),
    "stop": (0, -1, 0),
    "kick_under_load": (1, -1, 3),
}


def pulse(seed, side, fixture):
    body = SpatialBody()
    body.model.opt.gravity[:] = 0
    body.model.geom_contype[:] = 0
    body.model.geom_conaffinity[:] = 0
    sign = (1, -1)[side]
    root = np.random.default_rng(seed).normal(0, .002, 6)
    if side == 1:
        # Sagittal reflection of root translation and axial angular velocity.
        root *= [1, -1, 1, -1, 1, -1]
    body.data.qvel[:6] = root
    dof = body.model.jnt_dofadr[body.joints[JOINTS[side]]]
    angles = [[body.angles()[name] for name in JOINTS]]
    rates, commands, loads = [], [], []
    for tick in range(TICKS):
        motor, load, kick = FIXTURES[fixture] if tick >= LEAD else (1, -1, 0)
        if tick == LEAD:
            body.data.qvel[dof] += sign * kick
        command = np.zeros(2)
        resistance = np.zeros(2)
        command[side] = sign * motor
        resistance[side] = sign * load
        body.drive(dict(zip(JOINTS, command)))
        body.data.qfrc_applied[dof] = resistance[side]
        rates.append([body.velocities()[name] for name in JOINTS])
        commands.append(command)
        loads.append(resistance)
        body.step()
        angles.append([body.angles()[name] for name in JOINTS])
    return {
        "angle": np.array(angles),
        "rate": np.array(rates),
        "command": np.array(commands),
        "load": np.array(loads),
    }


def replay(physical):
    blocked = physical["blocked"]
    prediction = physical["free"]["rate"]
    rows = {}
    for fixture, episode in physical.items():
        if fixture == "free":
            continue
        # The common sense and prediction tapes are replay scaffolds.
        signals = {
            "angle": blocked["angle"][:-1],
            "rate": blocked["rate"],
            "prediction": prediction,
            "command": episode["command"],
            "load": episode["load"],
        }
        seams = []
        for seam_count in range(3):
            if seam_count:
                signals = {key: -value for key, value in signals.items()}
            command, load = signals["command"], signals["load"]
            opposition = np.maximum(0, -command * load)
            seams.append({
                **signals,
                "error": signals["rate"] - signals["prediction"],
                "opposition": opposition,
                "directed_opposition": np.sign(command) * opposition,
            })
        rows[fixture] = seams
    return rows


def verify(physical, replays):
    def reflect(tape):
        return -tape[:, ::-1]

    max_difference = 0.
    for name, right in physical[0].items():
        left = physical[1][name]
        for channel in right:
            expected = reflect(right[channel])
            max_difference = max(max_difference, float(np.max(np.abs(left[channel] - expected))))
            np.testing.assert_allclose(left[channel], expected, atol=ATOL, rtol=0,
                                       err_msg=f"physical {name} {channel}")
    for side in replays:
        for seams in side.values():
            for key, straight in seams[0].items():
                np.testing.assert_array_equal(seams[1][key], straight if key == "opposition" else -straight)
                np.testing.assert_array_equal(seams[2][key], straight)
            for seam_count, tape in enumerate(seams):
                np.testing.assert_array_equal(tape["error"], side["blocked"][seam_count]["error"])
        assert np.any(side["blocked"][0]["error"][LEAD:]), "empty error comparison"
    for name in replays[0]:
        for right, left in zip(replays[0][name], replays[1][name]):
            for key in right:
                expected = right[key][:, ::-1] if key == "opposition" else reflect(right[key])
                np.testing.assert_allclose(left[key], expected, atol=ATOL, rtol=0,
                                           err_msg=f"replay {name} {key}")
    return max_difference


def summarize(seed, side, physical, replays):
    polarity = (1, -1)[side]
    progress = {
        name: polarity * (tape["angle"][-1, side] - tape["angle"][LEAD, side])
        for name, tape in physical.items()
    }
    comparison = {}
    for name, seams in replays.items():
        tape = seams[0]
        window = slice(LEAD, TICKS)
        comparison[name] = {
            "error_rms": float(np.sqrt(np.mean(tape["error"][window, side] ** 2))),
            "command_in_request_direction": float(polarity * tape["command"][window, side].mean()),
            "load_in_request_direction": float(polarity * tape["load"][window, side].mean()),
            "opposition": float(tape["opposition"][window, side].mean()),
        }
    return {"seed": seed, "joint": JOINTS[side],
            "signed_progress_rad": progress, "matched_comparison": comparison}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "results/ankle_opposition_20261212.json")
    args = parser.parse_args()
    rows = []
    for seed in SEEDS:
        physical = [{name: pulse(seed, side, name) for name in FIXTURES} for side in range(2)]
        replays = [replay(episodes) for episodes in physical]
        difference = verify(physical, replays)
        summary = [summarize(seed, side, physical[side], replays[side]) for side in range(2)]
        rows.append({"summary": summary, "max_physical_mirror_difference": difference,
                     "physical": dict(zip(JOINTS, physical)), "replay": dict(zip(JOINTS, replays))})
        for row in summary:
            print(json.dumps(row))
    with args.out.open("x", encoding="utf-8") as file:
        json.dump({"mujoco": mujoco.__version__, "dt_s": .002, "fork_tick": LEAD,
                   "ankle_slots": JOINTS, "rows": rows}, file,
                  default=lambda tape: tape.tolist(), separators=(",", ":"), allow_nan=False)
        file.write("\n")


if __name__ == "__main__":
    main()
