"""Screen matched support-event durations on fresh toddler contact recordings."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from toddler_contact_continuity_probe import (
    BASELINE, EVENT, PLACEMENTS, cue_screen, encode, event_cues, load, make_ring,
    paired_cues, present, silence, transfer,
)


BODY_SEEDS = (101, 167, 223)
CONTACT_GAIN = 8.
CADENCE = 22
RELEASE = 80
MODES = ("captured", "long_same_peak", "long_equal_impulse")
METRICS = ("familiar", "mirror", "released")


def captures(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["runs"]

    from toddler_four_support_probe import trial

    runs = []
    for seed in BODY_SEEDS:
        for reflected in (False, True):
            for shove in (0, -1 if reflected else 1):
                run = trial(seed, servo=True, shove=shove, reflected=reflected, use_preload=True)
                run["frames"] = [{key: frame[key] for key in ("t", "support")}
                                 for frame in run["frames"]]
                runs.append(run)
    with path.open("x", encoding="utf-8") as handle:
        json.dump({"runs": runs}, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    return runs


def contact_duration(time, loads, arrows):
    start = (time >= BASELINE[0]) & (time < BASELINE[1])
    window = (time >= EVENT[0]) & (time < .83)
    packet = (time >= EVENT[0]) & (time < EVENT[1])
    lateral = arrows[..., 0] - arrows[:, :, start, 0].mean(axis=-1, keepdims=True)
    strength = np.linalg.norm(lateral, axis=1)
    half_peak = strength[:, packet].max(axis=1, keepdims=True) / 2
    pair_support = loads.sum(axis=-1) > .10

    def longest(row):
        boundaries = np.flatnonzero(np.diff(np.r_[False, row, False]))
        return int(max(np.diff(boundaries)[::2], default=0))

    return {
        "longest_half_peak_ticks": [longest(active) for active in strength[:, window] >= half_peak],
        "both_pairs_supported_ticks": (pair_support.all(axis=1)[:, window].sum(axis=-1)).tolist(),
        "checked_ticks": int(window.sum()),
    }


def replay_envelopes(signal):
    stretched = signal.repeat_interleave(2, dim=1)
    equal_impulse = stretched / 2
    assert torch.equal(stretched.amax(dim=1), signal.amax(dim=1))
    assert torch.allclose(equal_impulse.sum(dim=1), signal.sum(dim=1))
    return dict(zip(MODES, (signal, stretched, equal_impulse)))


def observe(ring, signal, rest=0):
    activity, trace = ring.h, ring.s
    silence(ring, signal, rest)
    result = present(ring, signal, gap=CADENCE - signal.shape[1])
    ring.h, ring.s = activity, trace
    return result


def one_trial(part, rule, placement, signal, mirror):
    base = make_ring(part, 1, placement, rule, batch=len(signal))
    silence(base, signal, 12)
    fresh = torch.stack((observe(base, signal), observe(base, mirror)))
    for _ in range(10):
        present(base, signal, gap=CADENCE - signal.shape[1])
    grown = transfer(base, make_ring(part, 2, placement, rule, batch=len(signal)))
    result = {"fresh": fresh}
    for arm, ring in (("fixed", base), ("grown", grown)):
        result[arm] = torch.stack((observe(ring, signal), observe(ring, mirror),
                                   observe(ring, signal, rest=RELEASE)))
    return result


def summarize(trials):
    fresh, fixed, grown = (torch.cat([trial[key] for trial in trials], dim=1).numpy()
                          for key in ("fresh", "fixed", "grown"))
    active = (fresh >= .1).all(axis=0)
    out = {"responsive_recording_placement_pairs": int(active.sum()),
           "fresh_response_median": np.median(fresh, axis=1).tolist()}
    if not active.any():
        return out, active, None
    ref = fresh[[0, 1, 0]][:, active]
    normalized = {}
    for key, branch in (("fixed", fixed), ("grown", grown)):
        normalized[key] = branch[:, active] / ref
        out[key] = dict(zip(METRICS, np.median(normalized[key], axis=1).tolist()))
        out[key]["release_rise"] = float(np.median(normalized[key][2] - normalized[key][0]))
    out["growth_error"] = dict(zip(METRICS, np.median(
        np.abs(normalized["grown"] - normalized["fixed"]), axis=1).tolist()))
    return out, active, fixed[0] / np.maximum(fresh[0], 1e-8)


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.capture.resolve() == args.out.resolve():
        parser.error("capture and result paths must differ")
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    pairs, mirror, time, loads, arrows = paired_cues(captures(args.capture))
    if sorted(set(seed for seed, _ in pairs)) != list(BODY_SEEDS):
        raise ValueError(f"Expected held-out body seeds {BODY_SEEDS}")
    shove, quiet = (event_cues(group.swapaxes(1, 2), time) for group in arrows)
    cues = cue_screen(shove, quiet, mirror, CONTACT_GAIN)
    duration = contact_duration(time, loads[0], arrows[0])
    print("contact duration", duration, flush=True)
    signals = replay_envelopes(encode(shove, gain=CONTACT_GAIN))
    checkpoints = {}
    for seed in (1, 2, 3):
        part, rule = load(seed)
        outcomes = {}
        for mode, signal in signals.items():
            trials = [one_trial(part, rule, placement, signal, signal[mirror])
                      for placement in PLACEMENTS]
            summary, active, ratio = summarize(trials)
            if mode == "captured":
                initial_active, initial_ratio = active, ratio
            elif ratio is not None and initial_ratio is not None:
                common = initial_active & active
                if common.any():
                    summary["matched_suppression_improvement_fixed"] = float(
                        np.median(initial_ratio[common] - ratio[common]))
            print(seed, mode, summary, flush=True)
            outcomes[mode] = {"summary": summary, "rows": [
                {arm: readings.tolist() for arm, readings in trial.items()} for trial in trials
            ]}
        checkpoints[seed] = outcomes
    result = {"capture": args.capture.name, "pairs": pairs, "placements": PLACEMENTS,
              "cue_screen": cues, "duration": duration,
              "cadence_ticks": CADENCE, "release_ticks": RELEASE, "checkpoints": checkpoints}
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")


if __name__ == "__main__":
    main()
