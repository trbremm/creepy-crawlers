"""Score the fixed histories from sphero/replay-bolt-effort-velocity.mjs."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import torch

from bolt_effort_replay import fp, simulate


def evidence(frames):
    """Mirror the archived integer-mm comparator and consecutive counter."""
    gap = []
    counts = []
    held = []
    count = 0
    latest = -1
    event = False
    for frame in frames:
        sample = frame["alignedTick"]
        fresh = sample is not None and sample > latest
        assert frame["fresh"] == fresh
        if sample is None:
            squared = 0
        else:
            assert frame["tick"] == sample + 3 or (sample == latest and frame["tick"] == sample + 4)
            squared = sum((x - y)**2 for x, y in zip(frame["encoderMm"], frame["inertialMm"]))
        if fresh:
            latest = sample
            count = min(3, count + 1) if squared >= 10000 else 0
            event = event or count == 3
        elif gap:
            assert squared == gap[-1]
        gap.append(squared)
        counts.append(count)
        held.append(event)
    return np.sqrt(gap), np.array(counts), held


def forecast_scores(run, horizon, ticks):
    frames = run["frames"]
    displacement = np.array([frames[t + horizon]["position"] for t in ticks]) - np.array(
        [frames[t]["position"] for t in ticks])
    forecast = np.array([frames[t]["forecast"] for t in ticks])
    zero_error = np.linalg.norm(displacement, axis=1)
    socket_error = np.linalg.norm(forecast - displacement, axis=1)
    forward = [np.cos(run["heading"]), np.sin(run["heading"])]
    return {
        "forward_mm": float(np.mean(displacement @ forward) * 1000),
        "zero_mae_mm": float(np.mean(zero_error) * 1000),
        "socket_mae_mm": float(np.mean(socket_error) * 1000),
        "improvement_mm": float(np.mean(zero_error - socket_error) * 1000),
        "median_abs_direction_deg": float(np.rad2deg(np.median(
            [abs(frames[t]["directionShift"]) for t in ticks]))),
        "command_changes": sum(frames[t]["socketCommand"] != frames[t]["mutedCommand"] for t in ticks),
        "queries": len(ticks),
    }


def assess(runs, active, onset, windows):
    worlds = {}
    for run, high in zip(runs, active):
        crossings = np.flatnonzero(high[onset:])
        worlds.setdefault((run["floor"], run["seed"]), {})[run["variant"]] = {
            "first_high_after_onset": int(crossings[0]) if len(crossings) else None,
            "approach_high": float(high[windows["early"] + windows["late"]].mean()),
            "late_high": float(high[windows["late"]].mean()),
            "recovery_high": float(high[windows["recovery"]].mean()),
        }
    results = []
    for (floor, seed), rows in worlds.items():
        sustained = rows["sustained"]
        first = sustained["first_high_after_onset"]
        criteria = {
            "on_time": first is not None and first <= 12,
            "late_high": sustained["late_high"] >= .80,
            "free_quiet": rows["free"]["approach_high"] <= .10,
            "brief_quiet": rows["brief"]["approach_high"] <= .10,
            "recovery_quiet": rows["recovery"]["recovery_high"] <= .10,
        }
        results.append(dict(floor=floor, seed=seed, passed=all(criteria.values()), criteria=criteria, rows=rows))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("histories", type=Path)
    parser.add_argument("output", type=Path, help="gzip JSON with inputs, replay traces and scores")
    args = parser.parse_args()
    data = json.loads(args.histories.read_text(encoding="utf-8"))
    runs = data["runs"]
    onset, release = data["onset"], data["release"]
    horizon = data["horizonTicks"]
    windows = {
        "early": list(range(onset + 8, onset + 21)),
        "late": list(range(onset + 24, onset + 41)),
        "recovery": list(range(release + 12, release + 25)),
    }
    forecast = {}
    for run in runs:
        world = forecast.setdefault((run["floor"], run["seed"]), {})
        run["scores"] = {name: forecast_scores(run, horizon, ticks) for name, ticks in windows.items()}
        run["scores"]["approach"] = forecast_scores(run, horizon, windows["early"] + windows["late"])
        world[run["variant"]] = run["scores"]["approach"]["improvement_mm"]
    forecast_passes = [
        dict(floor=floor, seed=seed, improvement_mm=scores,
             passed=scores["free"] >= 10 and scores["brief"] >= 10 and scores["sustained"] <= -10)
        for (floor, seed), scores in forecast.items()
    ]

    gaps, counts, held = zip(*(evidence(run["frames"]) for run in runs))
    high = np.stack(gaps) >= 100
    fresh = torch.tensor([[frame["fresh"] for frame in run["frames"]] for run in runs])
    u = torch.tensor(high, dtype=torch.float32) * .5
    for run, gap, count, event in zip(runs, gaps, counts, held):
        run.update(gap_mm=gap.tolist(), exact_count=count.tolist(), exact_held=event)
    comparisons = {
        "raw": assess(runs, high, onset, windows),
        "exact": assess(runs, np.stack(counts) == 3, onset, windows),
        "learned": [],
        "effort_muted": [],
    }
    for seed in (1, 2, 3):
        part = fp.load(f"effort_lp94_s{seed}")
        for placement in (11, 29, 47):
            traces, _ = simulate(part, torch.cat([u, torch.zeros_like(u)]), fresh.repeat(2, 1), 1., placement)
            learned, muted = np.split(traces, 2)
            for name, arm in (("learned", learned), ("effort_muted", muted)):
                assert np.isfinite(arm).all()
                for trace, mask in zip(arm, fresh.numpy()):
                    np.testing.assert_array_equal(trace[1:][~mask[1:]], trace[:-1][~mask[1:]])
                comparisons[name].append(dict(seed=seed, placement=placement,
                    worlds=assess(runs, arm >= .08, onset, windows), traces=arm.tolist()))

    print("Forecast improvement (mm) against zero, approach queries:")
    for row in forecast_passes:
        print(row["floor"], row["seed"], {k: round(v, 1) for k, v in row["improvement_mm"].items()})
    print("Forecast worlds passing:", sum(row["passed"] for row in forecast_passes), "/", len(forecast_passes))
    for name in ("raw", "exact", "learned", "effort_muted"):
        settings = ([{"worlds": comparisons[name]}] if name in ("raw", "exact") else comparisons[name])
        pass_counts = [sum(world["passed"] for world in setting["worlds"]) for setting in settings]
        print(name, "worlds passing by setting:", pass_counts)

    data.update(windows=windows, forecast_gate=forecast_passes, comparisons=comparisons)
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).encode("utf-8")
    with args.output.open("xb") as f:
        f.write(gzip.compress(payload, mtime=0))


if __name__ == "__main__":
    main()
