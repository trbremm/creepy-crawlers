"""Replay a touch reaction across midstream growth of its neural sampling density."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "neurons"))
from habit_school import PON, bump
from plastic import PlasticRing, Rule, TY

COLUMNS = 16
PLACEMENTS = (821, 822, 823)
WORLDS = 8
METRICS = ("familiar", "other_kind", "other_place", "rested", "new_tenth")


def load(seed):
    part = torch.load(ROOT / "library" / "parts" / f"habit_links_s{seed}.pt",
                      map_location="cpu", weights_only=True)
    rule = Rule()
    rule.load_state_dict({key[5:]: value for key, value in part.items()
                          if key.startswith("rule_")})
    return part, rule


def make_ring(part, density, placement, rule, batch=WORLDS):
    return PlasticRing(part, COLUMNS, density, np.random.default_rng(placement),
                       B=batch, jitter=density != 1, rule=rule)


def transfer(source, destination):
    # Identity belongs to the prototype and its touch column. The third axis
    # of s carries each input kind separately. Average replicas at the source.
    source_key = source.col * TY.K + source.pt
    destination_key = destination.col * TY.K + destination.pt
    size = COLUMNS * TY.K
    counts = torch.bincount(source_key, minlength=size)
    if not torch.all(counts[destination_key]):
        raise ValueError("Transfer requires a source sample of each destination prototype")
    batch = source.h.shape[0]
    activity = source.h.new_zeros(batch, size).index_add_(1, source_key, source.h)
    trace = source.s.new_zeros(batch, size, source.s.shape[2]).index_add_(
        1, source_key, source.s)
    destination.h = activity[:, destination_key] / counts[destination_key]
    destination.s = trace[:, destination_key] / counts[destination_key, None]
    return destination


def fixture(placement):
    rng = np.random.default_rng(20261212 + placement)
    angles = rng.uniform(0, 2 * np.pi, size=WORLDS)
    kinds = rng.permutation(np.arange(WORLDS) % 2)
    original = torch.tensor(np.stack([bump(angle, COLUMNS) for angle in angles]),
                            dtype=torch.float32)
    opposite = torch.tensor(np.stack([bump(angle + np.pi, COLUMNS) for angle in angles]),
                            dtype=torch.float32)
    channels = torch.nn.functional.one_hot(torch.tensor(kinds), num_classes=2)
    return (original[:, :, None] * channels[:, None],
            original[:, :, None] * (1 - channels[:, None]),
            opposite[:, :, None] * channels[:, None])


def tick(ring, signal, tune):
    response = ring.step(signal)
    if tune:
        # Tuning has one dimensionless gain for the whole ring and receives
        # the same local update as live plasticity before projecting to one.
        ring.s = ring.s.mean((1, 2), keepdim=True).expand_as(ring.s)
    return response


def quiet(ring, signal, ticks, tune):
    silent = torch.zeros_like(signal)
    for _ in range(ticks):
        tick(ring, silent, tune)


def pulse(ring, signal, tune, gap=6):
    readings = [tick(ring, signal, tune) for _ in range(PON)]
    readings.append(tick(ring, torch.zeros_like(signal), tune))
    shape = signal.sum(-1)
    response = (torch.stack(readings[1:]) * shape).sum(-1).mean(0)
    response = response / shape.square().sum(-1)
    quiet(ring, signal, gap - 1, tune)
    return response


def measure(ring, signals, tune=False):
    # Only the probe continuation forks. Both memories at the handoff above
    # came from one uninterrupted touch stream.
    activity, trace = ring.h, ring.s
    results = {}
    for name in METRICS:
        ring.h, ring.s = activity, trace
        if name == "rested":
            quiet(ring, signals[0], 80, tune)
        if name == "new_tenth":
            for _ in range(10):
                result = pulse(ring, signals[1], tune)
        else:
            index = {"other_kind": 1, "other_place": 2}.get(name, 0)
            result = pulse(ring, signals[index], tune)
        results[name] = result.tolist()
    ring.h, ring.s = activity, trace
    return results


def one_route(part, rule, placement):
    held_rule = Rule()
    held_rule.eta_raw.fill_(float("-inf"))
    held_rule.lam_raw.fill_(float("-inf"))
    signals = fixture(placement)
    live = make_ring(part, 1, placement, rule)
    tuned = make_ring(part, 1, placement, rule)
    quiet(live, signals[0], 12, False)
    quiet(tuned, signals[0], 12, True)
    routes = {}
    for density in (2, 3):
        for _ in range(10):
            pulse(live, signals[0], False)
            pulse(tuned, signals[0], True)
        routes[density] = {"same_density": measure(live, signals)}
        grown = transfer(live, make_ring(part, density, placement, rule))
        held = transfer(live, make_ring(part, density, placement, held_rule))
        erased = transfer(live, make_ring(part, density, placement, rule))
        erased.s.zero_()
        tuned = transfer(tuned, make_ring(part, density, placement, rule))
        routes[density].update(
            live=measure(grown, signals), held=measure(held, signals),
            erased=measure(erased, signals), tuning=measure(tuned, signals, tune=True),
        )
        live = grown
    return routes


def summarize(per_placement):
    def values(arm, measure_name):
        return np.array([value for rows in per_placement
                         for value in rows[arm][measure_name]])

    def median(vector):
        return round(float(np.median(vector)), 4)

    results = {}
    for arm in per_placement[0]:
        fresh = values(arm, "other_kind")
        familiar = values(arm, "familiar")
        place = values(arm, "other_place")
        results[arm] = {
            "response": {key: median(values(arm, key)) for key in METRICS},
            "familiar_error": median(np.abs(familiar - values("same_density", "familiar"))),
            "novel_kind_error": median(np.abs(fresh - values("same_density", "other_kind"))),
            "novel_place_error": median(np.abs(place - values("same_density", "other_place"))),
            "kind_contrast": median(fresh - familiar),
            "place_contrast": median(place - familiar),
            "rest_recovery": median(values(arm, "rested") - familiar),
            "new_tenth_relative": median(values(arm, "new_tenth") / np.maximum(fresh, 1e-6)),
        }
    return results


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"result already exists: {args.out}")
    records = {}
    for seed in (1, 2, 3):
        part, rule = load(seed)
        runs = [one_route(part, rule, placement) for placement in PLACEMENTS]
        records[seed] = {}
        for density in (2, 3):
            per_placement = [run[density] for run in runs]
            summary = summarize(per_placement)
            records[seed][density] = {"summary": summary, "rows": per_placement}
            print(f"seed {seed}, {density - 1}x -> {density}x")
            for arm, metrics in summary.items():
                print(f"  {arm:12s} {metrics}")
    result = {"touch_columns": COLUMNS, "placements": PLACEMENTS, "worlds": WORLDS,
              "checkpoint_results": records}
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
