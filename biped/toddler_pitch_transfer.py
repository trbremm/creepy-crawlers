"""Transfer quiet fore-aft compensation to live return with a frozen rear adder."""
import argparse
import json
from pathlib import Path
import torch
from toddler_live_pressure_brace_probe import ShelfPressure, fieldpart
from toddler_pitch_brace import run
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    landing = dict(landing=source["landing"], planted=source["selected"])
    trial = Trial(return_advance=.12, duration=6., touch=True)
    part = fieldpart.load("fsum_L1H3_s1")
    runs = []
    for quiet in (False, True):
        for mode in ("rear", "combined", "shelf"):
            if quiet and mode == "rear":
                continue
            for seed in (6491,6493,6497):
                for flip in (False,True):
                    shelf = ShelfPressure(part,19) if mode == "shelf" else None
                    row = run(trial, seed, flip, "shoulder", 0. if mode == "rear" else .003,
                              True, shelf, None if quiet else landing, offsets, 11.342)
                    row.update(quiet=quiet, mode=mode)
                    runs.append(row)
                    if not flip:
                        print(quiet, mode, seed, row["first_violation"], row["sustained"],
                              round(row["forward_mm"],1), round(row["lateral_mm"],1), flush=True)
    with args.out.open("x") as file:
        json.dump(dict(points=base["points"], dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
