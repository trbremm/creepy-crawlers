"""Time the T comparator with relay decay and fixed socket extensions."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

import t_equality_probe as t

FAST = 0.75
SKEW = 6


def spectrum(sections, rate):
    update = (1 - rate) * np.eye(sections) + rate * np.eye(sections, k=-1)
    return dict(update=update.tolist(), poles=np.linalg.eigvals(update).tolist())


def extend(trace):
    state = np.zeros_like(trace[0])
    output = []
    for drive in trace:
        state += t.LEAK * (drive - state)
        output.append(state.copy())
    return np.array(output)


def socket_extension(signals, delays):
    shifted = signals.copy()
    for arm, delay in enumerate(delays):
        if delay:
            shifted[:delay, :, arm] = signals[0, :, arm]
            shifted[delay:, :, arm] = signals[:-delay, :, arm]
    return shifted


def recording(rows, contacts, rate, delays=(0, 0), stem_sections=1):
    values, presence = t.streams(rows)
    values = socket_extension(values, delays)
    presence = socket_extension(presence, delays)
    lanes = len(contacts)
    noise = np.zeros((*values.shape, lanes))
    trace = t.simulate(values, presence, noise, np.ones((2, lanes)), contacts, arm_rate=rate)["leaky"]
    if stem_sections == 2:
        trace = extend(trace)
    return t.examine(trace[t.TICKS:], rows)


def main():
    old = t.cases()
    simultaneous = {name: old[name] for name in ("fine", "to_tie", "from_tie", "reversal", "missing", "lost")}
    tied = [row for row in old["fine"] if row["wanted"]]
    skewed = {"skew_tie": tied, "skew_reversal": old["reversal"]}
    worlds = []
    for seed, lanes in product(t.SEEDS, t.LANES):
        jitter = np.random.default_rng(seed).uniform(-0.03, 0.03, (3, lanes, 3))
        contacts = t.facing_sockets(t.crossbar(lanes, jitter, False))
        same_time = {}
        for name, rate, sections in (("baseline", t.LEAK, 1), ("fast_arm", FAST, 1),
                                     ("two_stem", t.LEAK, 2), ("fast_two_stem", FAST, 2)):
            same_time[name] = {case: recording(rows, contacts, rate, stem_sections=sections)
                               for case, rows in simultaneous.items()}
        skew_tests = {}
        for slow_arm in (0, 1):
            only = (SKEW, 0) if slow_arm == 0 else (0, SKEW)
            variants = (("unmatched", only, t.LEAK), ("matched", (SKEW, SKEW), t.LEAK),
                        ("wrong_side", tuple(2 * d for d in only), t.LEAK),
                        ("fast_matched", (SKEW, SKEW), FAST))
            skew_tests[str(slow_arm)] = {
                name: dict(total_delay=delay,
                           exams={case: recording(rows, contacts, rate, delay) for case, rows in skewed.items()})
                for name, delay, rate in variants
            }
        worlds.append(dict(seed=seed, lanes=lanes, contacts=contacts.astype(int).tolist(),
                           simultaneous=same_time, skew=skew_tests))

    spectra = dict(standard_arm=spectrum(3, t.LEAK), fast_arm=spectrum(3, FAST),
                   single_stem=spectrum(1, t.LEAK), extended_stem=spectrum(2, t.LEAK),
                   extension=spectrum(SKEW, 1))
    report = dict(spectra=spectra, observation_ticks=t.TICKS, physical_skew=SKEW,
                  simultaneous_fixtures=simultaneous, skew_fixtures=skewed, worlds=worlds)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"t_timing_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


if __name__ == "__main__":
    main()
