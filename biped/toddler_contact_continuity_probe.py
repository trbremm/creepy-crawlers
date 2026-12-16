"""Replay toddler support events through an actively growing touch memory."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from toddler_captured_pressure_replay import pair_pressures, replay_support_pairs
from toddler_continuity_probe import COLUMNS, PLACEMENTS, ROOT, bump, load, make_ring, transfer


SOURCE = ROOT / "biped" / "results" / "toddler_four_preload_20261212.json"
BASELINE = (.40, .49)
EVENT = (.50, .65)
GAIN = 4.
GAP = 6
PATCH_ANGLES = np.array([[0., np.pi], [.5 * np.pi, 1.5 * np.pi]])
PATCH_BUMPS = np.array([[bump(angle, COLUMNS) for angle in pair] for pair in PATCH_ANGLES])


def event_cues(arrows, time):
    baseline = (time >= BASELINE[0]) & (time < BASELINE[1])
    window = (time >= EVENT[0]) & (time < EVENT[1])
    if np.count_nonzero(window) != 8 or np.count_nonzero(baseline) != 5:
        raise ValueError("Expected five baseline and eight event frames at 20 ms")
    signed = arrows[..., 0]
    return signed[:, window] - signed[:, baseline].mean(axis=1, keepdims=True)


def encode(change, side_blind=False, gain=GAIN):
    positive = np.clip(gain * change, 0., 1.)
    negative = np.clip(-gain * change, 0., 1.)
    if side_blind:
        positive = negative = (positive + negative) / 2
    pattern = np.einsum("btps,psc->btc", np.stack((positive, negative), axis=-1), PATCH_BUMPS)
    if pattern.max() > 1.001:
        raise ValueError("Encoded support exceeds the shelf touch port's [0, 1] range")
    channels = np.stack((pattern, np.zeros_like(pattern)), axis=-1)
    return torch.as_tensor(channels, dtype=torch.float32)


def cue_screen(shove, quiet, mirror_order, gain):
    signed = encode(shove, gain=gain).numpy()
    unsigned = encode(shove, side_blind=True, gain=gain).numpy()
    unsigned_mirror = encode(-shove, side_blind=True, gain=gain).numpy()
    assert np.array_equal(unsigned, unsigned_mirror)
    assert np.allclose(encode(-shove, gain=gain).numpy(), np.roll(signed, COLUMNS // 2, axis=2))

    def relative_amplitude(difference, reference):
        axes = tuple(range(1, reference.ndim))
        return (np.sqrt(np.mean(difference ** 2, axis=axes))
                / np.maximum(np.sqrt(np.mean(reference ** 2, axis=axes)), 1e-8)).tolist()

    physical_mirror = shove[mirror_order]
    return {
        "physical_swap_signed_error": relative_amplitude(physical_mirror + shove, shove),
        "physical_swap_side_blind_error": relative_amplitude(unsigned[mirror_order] - unsigned,
                                                             unsigned),
        "quiet_to_shove_amplitude": relative_amplitude(quiet, shove),
        "exact_swap_side_blind_collision": True,
        "gain_clipped_pair_ticks": int(np.count_nonzero(np.abs(shove) * gain > 1.)),
        "total_pair_ticks": shove.size,
    }


def silence(ring, signal, ticks):
    empty = torch.zeros_like(signal[:, 0])
    for _ in range(ticks):
        ring.step(empty)


def present(ring, signal, gap=GAP):
    responses = [ring.step(frame) for frame in signal.unbind(1)]
    responses.append(ring.step(torch.zeros_like(signal[:, 0])))
    shape = signal[..., 0]
    response = (torch.stack(responses[1:], dim=1) * shape).sum((1, 2))
    response = response / shape.sum((1, 2)).clamp(min=1e-8)
    silence(ring, signal, gap - 1)
    return response


def measure(ring, event):
    activity, trace = ring.h, ring.s
    response = present(ring, event)
    ring.h, ring.s = activity, trace
    return response


def fork_scores(ring, familiar, other):
    activity, trace = ring.h, ring.s
    before = torch.stack((measure(ring, familiar), measure(ring, other)))
    present(ring, other)
    after = torch.stack((measure(ring, familiar), measure(ring, other)))
    ring.h, ring.s = activity, trace
    return {"before": before, "after": after}


def raw_responses(part, rule, placement, familiar, other, blind, blind_other):
    def ring(density):
        return make_ring(part, density, placement, rule, batch=len(familiar))

    live = ring(1)
    pooled = ring(1)
    silence(live, familiar, 12)
    silence(pooled, blind, 12)
    fresh = torch.stack((measure(live, familiar), measure(live, other)))
    blind_fresh = torch.stack((measure(pooled, blind), measure(pooled, blind_other)))
    for _ in range(10):
        present(live, familiar)
        present(pooled, blind)

    carried = transfer(live, ring(2))
    erased = transfer(live, ring(2))
    erased.s.zero_()
    blind_carried = transfer(pooled, ring(2))
    return {
        "same_density": {"fresh": fresh, **fork_scores(live, familiar, other)},
        "carried": {"fresh": fresh, **fork_scores(carried, familiar, other)},
        "erased": {"fresh": fresh, **fork_scores(erased, familiar, other)},
        "side_blind_same_density": {"fresh": blind_fresh, **fork_scores(pooled, blind, blind_other)},
        "side_blind": {"fresh": blind_fresh, **fork_scores(blind_carried, blind, blind_other)},
    }


def summarize(trials):
    def read(arm, metric):
        return torch.cat([trial[arm][metric] for trial in trials], dim=1).numpy()

    scores = {}
    for arm in trials[0]:
        fresh = read(arm, "fresh")
        active = (fresh >= .1).all(axis=0)
        scores[arm] = {"responsive_pairs": int(active.sum()), "total_pairs": len(active),
                       "median_fresh": np.median(fresh, axis=1).tolist()}
        if not active.any():
            continue
        fresh = fresh[:, active]
        baseline = "side_blind_same_density" if arm.startswith("side_blind") else "same_density"
        for metric in ("before", "after"):
            observed = read(arm, metric)[:, active]
            normalized = observed / fresh
            scores[arm][metric] = np.median(normalized, axis=1).tolist()
            scores[arm][f"{metric}_novelty"] = float(np.median(normalized[1] - normalized[0]))
            scores[arm][f"{metric}_error_vs_same"] = np.median(
                np.abs(observed - read(baseline, metric)[:, active]) / fresh, axis=1).tolist()
    sensitive = (read("carried", "fresh") >= .1).all(axis=0)
    if sensitive.any():
        fresh = read("carried", "fresh")[0, sensitive]
        for metric in ("before", "after"):
            gain = read("erased", metric)[0, sensitive] - read("carried", metric)[0, sensitive]
            scores["erased"][f"{metric}_rise_vs_carried"] = float(np.median(gain / fresh))
    return scores


def paired_cues(runs):
    matched = {(run["seed"], run["reflected"], bool(run["shove"])): run for run in runs}
    pairs = sorted((seed, side) for seed, side, shove in matched if shove)
    if len(matched) != len(runs) or len(matched) != len(pairs) * 2:
        raise ValueError("Expected distinct symmetric shove and no-shove recordings")
    mirror_order = [pairs.index((seed, not side)) for seed, side in pairs]
    time = np.array([frame["t"] for frame in runs[0]["frames"]])
    if any([frame["t"] for frame in run["frames"]] != time.tolist() for run in runs):
        raise ValueError("All recordings must use the same sensory clock")
    loads = np.array([[pair_pressures(matched[seed, side, shove]["frames"])
                       for seed, side in pairs] for shove in (True, False)])
    arrows = replay_support_pairs(loads, seed=1, density=1., placement=11, gain=.5)
    return pairs, mirror_order, time, loads, arrows


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", default=SOURCE, type=Path)
    parser.add_argument("--gain", default=GAIN, type=float, help="fixed support-to-touch gain")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    if not np.isfinite(args.gain) or args.gain <= 0:
        parser.error("touch gain must be finite and positive")
    runs = json.loads(args.capture.read_text(encoding="utf-8"))["runs"]
    pairs, mirror_order, time, _, arrows = paired_cues(runs)
    shove, quiet = (event_cues(group.swapaxes(1, 2), time) for group in arrows)
    cue = cue_screen(shove, quiet, mirror_order, args.gain)
    print("contact cue", {key: np.round(value, 3).tolist() if isinstance(value, list) else value
                          for key, value in cue.items()},
          flush=True)
    familiar = encode(shove, gain=args.gain)
    blind = encode(shove, side_blind=True, gain=args.gain)
    results = {}
    for seed in (1, 2, 3):
        part, rule = load(seed)
        trials = [raw_responses(part, rule, placement, familiar, familiar[mirror_order],
                                blind, blind[mirror_order])
                  for placement in PLACEMENTS]
        summary = summarize(trials)
        results[seed] = {"summary": summary, "raw": {
            placement: {arm: {phase: values.tolist() for phase, values in measures.items()}
                        for arm, measures in trial.items()}
            for placement, trial in zip(PLACEMENTS, trials)
        }}
        print(f"seed {seed}", summary, flush=True)
    output = {"capture": args.capture.name, "touch_gain": args.gain,
              "pairs": pairs, "mirror_order": mirror_order,
              "cue_screen": cue, "shove_change": shove.tolist(),
              "quiet_change": quiet.tolist(), "checkpoints": results}
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2, allow_nan=False)
        handle.write("\n")


if __name__ == "__main__":
    main()
