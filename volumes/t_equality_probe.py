"""Compare affirmative equality stems behind the same opposed sockets."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from chevron_probe import LANES, LEAK, SEEDS, THRESHOLD, TICKS, facing_sockets, fixtures, opposed_drive

PRESENCE = 1.8
STEM = 0.8
DELAY = 2
ARMS = ("direct", "leaky", "delay", "no_presence", "bent")


def crossbar(lanes, jitter, bent):
    height = np.arange(3) if bent else np.zeros(3)
    half = np.stack(np.broadcast_arrays(
        np.array([1.55, 0.95, 0.35])[:, None], height[:, None], np.arange(lanes)
    ), axis=-1) + jitter
    return np.stack((half, half * [-1, 1, 1]), axis=1)


def cases():
    fine = fixtures()["fine"]
    anchors = fine[fine[:, 0] == fine[:, 1], 0]
    gaps = (1 / 128, 1 / 16, 0.75)
    exam = {}

    def add(name, before, after, before_present=(1, 1), after_present=(1, 1), delay=0):
        wanted = bool(all(after_present) and after[0] == after[1])
        exam.setdefault(name, []).append(dict(before=before, after=after,
                                                before_present=before_present,
                                                after_present=after_present,
                                                delay=delay, wanted=wanted))

    for a, b in fine:
        for name in ("fine", "noise", "mismatch"):
            add(name, (0, 0), (a, b), before_present=(0, 0))
    for value, side in product(anchors, (-1, 1)):
        tie = (value, value)
        unequal = (value + side / 128, value)
        add("to_tie", unequal, tie)
        add("from_tie", tie, unequal)
    for value, first, last, side in product((-0.75, 0, 0.75), gaps, gaps, (-1, 1)):
        add("reversal", (value + side * first, value), (value - side * last, value))
    for value in anchors:
        tie = (value, value)
        for present in ((0, 0), (0, 1), (1, 0)):
            add("missing", (0, 0), tie, before_present=(0, 0), after_present=present)
            add("lost", tie, tie, after_present=present)
        for delay in (-6, 6):
            add("staggered", (0, 0), tie, before_present=(0, 0), delay=delay)
    return exam


def streams(rows):
    values = np.array([[row["before"], row["after"]] for row in rows]).transpose(1, 0, 2)
    presence = np.array([[row["before_present"], row["after_present"]] for row in rows]).transpose(1, 0, 2)
    values = np.repeat(values, TICKS, axis=0)
    presence = np.repeat(presence, TICKS, axis=0)
    for i, row in enumerate(rows):
        delay = row["delay"]
        if delay:
            presence[TICKS:TICKS + abs(delay), i, int(delay > 0)] = 0
    return values, presence


def simulate(values, presence, changes, gains, contacts, arm_rate=LEAK):
    n, lanes = len(values[0]), len(contacts)
    arms = np.zeros((3, n, 2, lanes))
    carriers = np.zeros((3, n, 2))
    leaky = np.zeros(n)
    direct, accumulated, bypass = [], [], []
    for value, present, noise in zip(values, presence, changes, strict=True):
        residual = opposed_drive(arms[-1], contacts)
        balanced = np.max(residual, axis=1) <= THRESHOLD
        paired = carriers[-1].sum(axis=1) > PRESENCE
        agreement = balanced.mean(axis=1) * paired
        leaky += LEAK * (agreement - leaky)
        direct.append(agreement)
        accumulated.append(leaky.copy())
        bypass.append(balanced.mean(axis=1))
        written = (value[..., None] * gains + noise) * present[..., None]
        arms += arm_rate * (np.concatenate((written[None], arms[:-1])) - arms)
        carriers += arm_rate * (np.concatenate((present[None], carriers[:-1])) - carriers)
    direct = np.array(direct)
    delayed = np.concatenate((np.zeros((DELAY, n)), direct[:-DELAY]))
    return dict(direct=direct, leaky=np.array(accumulated), delay=delayed, no_presence=np.array(bypass))


def examine(trace, rows):
    active = trace > STEM
    correct = active == np.array([row["wanted"] for row in rows])
    stable = np.logical_and.accumulate(correct[::-1], axis=0)[::-1]
    settle = np.where(stable.any(axis=0), stable.argmax(axis=0) + 1, 0)
    return dict(output=trace.T.tolist(), settle=settle.tolist(), final_ok=int(correct[-1].sum()),
                ever_live=int(active.any(axis=0).sum()))


def world(seed, lanes, exams):
    rng = np.random.default_rng(seed)
    jitter = rng.uniform(-0.03, 0.03, (3, lanes, 3))
    points, bend = (crossbar(lanes, jitter, bent) for bent in (False, True))
    contacts, bent_contacts = map(facing_sockets, (points, bend))
    assert np.array_equal(contacts, np.eye(lanes, dtype=bool))
    assert np.array_equal(contacts, bent_contacts)
    mismatch = rng.uniform(0.99, 1.01, (2, lanes))
    outcomes, replay = {}, {}
    for name, rows in exams.items():
        values, presence = streams(rows)
        noise = (rng.uniform(-0.004, 0.004, (2 * TICKS, len(rows), 2, lanes)) if name == "noise"
                 else np.zeros((2 * TICKS, len(rows), 2, lanes)))
        gains = mismatch if name == "mismatch" else np.ones((2, lanes))
        traces = simulate(values, presence, noise, gains, contacts)
        traces["bent"] = simulate(values, presence, noise, gains, bent_contacts)["leaky"]
        assert np.array_equal(traces["leaky"], traces["bent"])
        outcomes[name] = {arm: examine(trace[TICKS:], rows) for arm, trace in traces.items()}
        if seed == 11 and lanes == 8 and name in ("reversal", "to_tie", "missing", "lost", "noise", "mismatch"):
            index = next(i for i, row in enumerate(rows)
                         if row["after"][0] == 0) if name != "reversal" else 0
            replay[name] = dict(case=rows[index], traces={arm: trace[TICKS:, index].tolist()
                                                           for arm, trace in traces.items()})
    return dict(seed=seed, lanes=lanes, points=points.tolist(), bent_points=bend.tolist(),
                contacts=contacts.astype(int).tolist(), gain_error=mismatch.tolist(), exams=outcomes), replay


def main():
    exams = cases()
    worlds = []
    replay = {}
    for seed, lanes in product(SEEDS, LANES):
        result, examples = world(seed, lanes, exams)
        worlds.append(result)
        replay.update(examples)
    report = dict(arm_leak=LEAK, presence_threshold=PRESENCE, residual_threshold=THRESHOLD,
                  stem_threshold=STEM, ticks=TICKS, delay=DELAY, fixtures=exams, worlds=worlds, replay=replay)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"t_equality_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    for exam, rows in exams.items():
        print(exam, len(rows) * len(worlds), {arm: (
            sum(w["exams"][exam][arm]["final_ok"] for w in worlds),
            sum(w["exams"][exam][arm]["ever_live"] for w in worlds)) for arm in ARMS})
    print(path)


if __name__ == "__main__":
    main()
