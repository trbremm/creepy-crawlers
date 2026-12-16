"""Compare head pitch and pressure trends during uncorrected forward drift."""
import argparse
import json
from pathlib import Path
import numpy as np
from toddler_landing_reference import trend
from toddler_rear_brace import RearBrace
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    trial = Trial(return_advance=.12, touch=True)
    assert trial.b.model.sensor("vestibular_gyro").id == trial.b.vestibular_sensors["gyro"]
    runs = []
    for quiet in (False, True):
        options = {} if quiet else dict(landing=source["landing"], planted=source["selected"])
        for seed in (6541,6543,6547):
            for flip in (False,True):
                frames = trial.run(np.zeros(len(offsets)) if quiet else offsets, seed, flip,
                                   test=True, pressure_response=RearBrace(1), **options)[::10]
                gyro = np.array([f["gyro_rad_s"] for f in frames[90:131]])
                if flip:
                    np.testing.assert_allclose(gyro, np.array(runs[-1]["gyro"])*[-1,1,-1], atol=1e-8)
                delta = 1000*(frames[90]["back"]-frames[130]["back"])
                print(quiet, seed, flip, round(delta,3), np.round(trend(frames),3), gyro.mean(0).round(5))
                runs.append(dict(quiet=quiet, seed=seed, flip=flip, forward_mm=delta,
                                 trend_n_mm=trend(frames), gyro=gyro.tolist(), frames=frames))
    with args.out.open("x") as file:
        json.dump(dict(points=base["points"], runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
