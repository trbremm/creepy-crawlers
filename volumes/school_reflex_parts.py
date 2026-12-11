"""Fit isolated charge, arming and pending transitions, then close the learned reflex."""

from datetime import datetime, timezone
from itertools import product
import json

import numpy as np

from train_local_reflex import HERE, SEEDS, TICKS, act_list, corpus, design, inputs, returned, verify_teacher


TEST = (311, 313, 317)


def categorical(features, labels, size):
    """Fit one-hot local transitions and freeze their categorical readout."""
    basis = np.eye(size)[features]
    outcomes = np.eye(max(labels) + 1)[labels]
    weights, *_ = np.linalg.lstsq(basis, outcomes, rcond=None)
    predicted = weights.argmax(axis=1)
    np.testing.assert_array_equal(predicted[features], labels)
    return predicted.tolist()


def arming(rng):
    # The existing teacher clears on relief and re-arms on a stimulus.
    examples = list(product(range(2), repeat=3)) * 8
    rng.shuffle(examples)
    features, labels = [], []
    for old, stimulus, relief in examples:
        features.append(old * 4 + stimulus * 2 + relief)
        labels.append(int(not relief and bool(stimulus or old)))
    return categorical(features, labels, 8)


def storage(rng, spec):
    signal = rng.integers(-96, 97, size=2048) / 8
    old = rng.integers(-96, 97, size=2048) / 8
    gain = [spec["quiet_gain_numerator"], spec["small_signal_gain_numerators"]["relief_switch"]]
    gain = np.array(gain) / spec["gain_denominator"]
    bounds, gains, ingress = [], [], []
    for coefficient in gain:
        target = np.clip(coefficient * old + signal, -spec["clip"], spec["clip"])
        low, high = float(target.min()), float(target.max())
        assert low == -high
        linear = (target > low) & (target < high)
        estimate, *_ = np.linalg.lstsq(np.stack((old, signal), axis=1)[linear], target[linear], rcond=None)
        fitted = np.round(estimate * 8) / 8
        np.testing.assert_array_equal(np.clip(fitted[0] * old + fitted[1] * signal, low, high), target)
        bounds.append(high)
        gains.append(float(fitted[0]))
        ingress.append(float(fitted[1]))
    assert bounds[0] == bounds[1] and ingress[0] == ingress[1]

    # The motor port needs a boundary at which a class first appears over a symmetric sweep.
    candidates = np.arange(-bounds[0], bounds[0] + 1/8, 1/8)
    rng.shuffle(candidates)
    labels = np.where(abs(candidates) >= spec["threshold"], np.sign(candidates), 0)
    boundary = float(candidates[labels > 0].min())
    assert boundary == abs(candidates[labels < 0].max())
    np.testing.assert_array_equal(np.where(abs(candidates) >= boundary, np.sign(candidates), 0), labels)
    return dict(bound=bounds[0], gain=gains, ingress=ingress[0], boundary=boundary)


def pending(rng):
    # Each category represents a distinct local pending state, with zero open.
    examples = list(product(range(7), range(2), (-1, 0, 1))) * 8
    rng.shuffle(examples)
    features, labels = [], []
    for previous, relief, potential in examples:
        open_now = previous in (0, 6) or relief
        action = potential if open_now else 0
        target = 1 if action else (0 if open_now else previous + 1)
        features.append(previous * 6 + relief * 3 + potential + 1)
        labels.append(target * 3 + action + 1)
    fitted = categorical(features, labels, 42)
    return [[value // 3, value % 3 - 1] for value in fitted]


def school(seed, spec):
    rng = np.random.default_rng(seed)
    return {"arm": arming(rng), "charge": storage(rng, spec), "pending": pending(rng)}


def simulate(part, scenarios, *, acceptance=True):
    """Run only the learned part and plant, with no executable teacher state."""
    stimulus, enabled, delay = inputs(scenarios)
    size = len(scenarios)
    cap, armed, waiting = np.zeros(size), np.ones(size, dtype=int), np.zeros(size, dtype=int)
    history, attempts, charge = (np.zeros_like(stimulus) for _ in range(3))
    gate = np.array(part["arm"])
    gains = np.array(part["charge"]["gain"])
    boundary = part["charge"]["boundary"]
    bound = part["charge"]["bound"]
    transitions = np.array(part["pending"])
    completion = np.array(part["completion"]) if "completion" in part else None
    done = np.zeros(size, dtype=int)
    for tick in range(TICKS):
        relief = returned(history, delay, tick)
        armed = gate[armed * 4 + 2 * (stimulus[tick] != 0) + (relief != 0)]
        cap = np.clip(cap * gains[armed] + part["charge"]["ingress"] * (stimulus[tick] + 8 * relief), -bound, bound)
        potential = np.where(abs(cap) >= boundary, np.sign(cap), 0).astype(int)
        if completion is not None:
            receipt = (history[tick - 1] != 0) if acceptance and tick else np.zeros(size, dtype=bool)
            present = stimulus[tick] != 0
            done, potential = completion[done * 12 + 6 * present + 3 * receipt + potential + 1].T
        waiting, action = transitions[waiting * 6 + 3 * (relief != 0) + potential + 1].T
        attempts[tick] = action
        history[tick] = action * enabled[tick]
        charge[tick] = cap
    return attempts, history, charge


def main():
    spec = json.loads((HERE / "reflex_graph.json").read_text())
    fixtures = [dict(case, world_seed=seed) for seed in TEST for case in design(seed, False)]
    expected_attempts, expected_charge, _, expected_realized = corpus(fixtures)
    verify_teacher(fixtures, expected_attempts, expected_charge, expected_realized)
    models = []
    for seed in SEEDS:
        part = school(seed, spec)
        attempts, realized, charge = simulate(part, fixtures)
        np.testing.assert_array_equal(attempts, expected_attempts)
        np.testing.assert_array_equal(realized, expected_realized)
        np.testing.assert_allclose(charge, expected_charge * 12, rtol=0, atol=2e-15)
        models.append(dict(seed=seed, part=part, exact=len(fixtures), wrong_sign_events=sum(
            int(np.count_nonzero(realized[:, i] * row["sign"] < 0)) for i, row in enumerate(fixtures))))
    rows = [
        dict(**{k: v for k, v in case.items() if k not in ("stimulus", "enable")},
             attempts=act_list(attempts[:, i]), realized=act_list(realized[:, i]),
             charge=charge[:, i].tolist())
        for i, case in enumerate(fixtures)
    ]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"local_reflex_parts_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump({"models": models, "fixtures": rows}, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    for model in models:
        print(model["seed"], model["exact"], "/", len(fixtures), "exact fixtures;",
              model["wrong_sign_events"], "inherited wrong-way acts")
    print(path)


if __name__ == "__main__":
    main()
