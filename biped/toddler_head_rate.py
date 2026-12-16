"""Compare pitch rate feedback with signed and disconnected live controls."""
import argparse
import json
from pathlib import Path
import numpy as np
from toddler_palm_return import BASELINE
from toddler_rear_brace import RearBrace, evaluate
from toddler_weight_shift import NAMES, Trial


class HeadRate:
    def __init__(self, gain):
        self.gain = gain
        self.rate = 0.

    def __call__(self, time, gyro):
        if time < 1.8:
            return {}
        self.rate += (1-np.exp(-.02/.1))*(gyro[1]-self.rate)
        pitch = float(np.clip(self.gain*self.rate, -.16, .16))
        return {s+"_shoulder_pitch": pitch for s in ("left", "right")}


def pull(trial, tick, target):
    d = trial.b.data
    d.xfrc_applied[d.body("pelvis").id, 0] = -.10*trial.weight if 1.8 <= tick*trial.dt < 2 else 0.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    trial = Trial(return_advance=.12, duration=6., touch=True)
    runs = []
    for quiet in (False, True):
        options = {} if quiet else dict(landing=source["landing"], planted=source["selected"])
        for mode, gain in (("zero",0.), ("positive",.20), ("negative",-.20), ("pull",0.)):
            if not quiet and mode == "pull":
                continue
            for seed in (6571,6573,6577):
                for flip in (False,True):
                    frames = trial.run(np.zeros(len(offsets)) if quiet else offsets, seed, flip,
                                       test=True, pressure_response=RearBrace(1),
                                       gyro_response=HeadRate(gain),
                                       diagnostic=pull if mode == "pull" else None, **options)
                    result = evaluate(frames, trial.dt, quiet)
                    samples = frames[::10]
                    window = samples[90:131]
                    gyro = np.array([f["gyro_rad_s"][1] for f in window])
                    clipped = sum(abs(f["response_rad"]["left_shoulder_pitch"]) >= .16 for f in window)
                    dx = 1000*(window[0]["back"]-window[10]["back"])
                    row = dict(quiet=quiet, mode=mode, seed=seed, flip=flip, gain=gain,
                               rms=float(np.sqrt(np.mean(gyro**2))), clipped=clipped,
                               pitch_rate=float(gyro[:10].mean()), dx_mm=dx, frames=samples, **result)
                    runs.append(row)
                    if not flip:
                        print(quiet, mode, seed, row["first_violation"], row["sustained"],
                              round(row["forward_mm"],2), round(row["rms"],3), clipped,
                              round(dx,2), round(row["pitch_rate"],4), flush=True)
    with args.out.open("x") as file:
        json.dump(dict(points=base["points"], dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
