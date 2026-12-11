"""Screen one local decay eigenvalue, then train and freeze it if feasible."""

import argparse
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from leaky_funnel_probe import COUNT, GAPS, SEEDS, STRESSES, fixtures, flow, lead_trace

POLES = (0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75)
TRAIN_SEEDS = ((101, 103, 107), (109, 113, 127), (131, 137, 139), (149, 151, 157))
TEST_SEEDS = (211, 223, 227, 229, 233, 239)
TEST_STRESS = {f"joint_{i}": (i, True, True) for i in (1, 2, 3)}
TEST_STRESS["mismatch"] = (0, False, True)


def write(name, report):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"eigen_dial_{name}_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


def pulse_tests(pole):
    tests = []
    for side, ticks in product((0, 1), (1, 2)):
        lead = np.eye(2, dtype=bool)[side]
        blank = np.zeros(2, dtype=bool)
        for tail in ([blank] * 4, [~lead] * 10, [blank] + [lead] * ticks):
            state = np.zeros(2)
            observed = []
            for votes in [lead] * ticks + tail:
                state = lead_trace(state, votes, pole)
                observed.append((state > 0.8).tolist())
            tests.append(dict(wrong_side=side, length=ticks, inputs=[p.tolist() for p in [lead] * ticks + tail],
                              active=observed, false_pulse=any(row[side] for row in observed)))
    state = np.zeros(2)
    release = {}
    for side in (0, 1):
        votes = np.array([0.75, 0.0]) if side == 0 else np.array([0.0, 0.75])
        state.fill(0)
        for tick in range(1, 25):
            state = lead_trace(state, votes > 0.5, pole)
            if state[side] > 0.8:
                release[side] = tick
                break
    assert set(release) == {0, 1}
    return dict(pulses=tests, sustained=[release[side] for side in (0, 1)])


def screen():
    controls = {(seed, load, stress, policy): flow(seed, load, stress, (policy,))
                for seed, load, stress, policy in product(SEEDS, GAPS, STRESSES, ("delay", "leaky"))}
    values = {(seed, load): fixtures(seed, load)[0] for seed, load in product(SEEDS, GAPS)}
    settings, feasible = [], []
    for pole in POLES:
        rows = [flow(seed, load, stress, ("dial",), pole=pole) for seed, load, stress in product(SEEDS, GAPS, STRESSES)]
        pulses = pulse_tests(pole)
        nominal = [row for row in rows if row["load"] == "nominal"]
        stress_rows = [row for row in nominal if row["stress"] in ("skew", "combined")]
        stale = sum(event["exit"] - event["entry"] < STRESSES[row["stress"]][0] and
                    event["outlet"] != int(values[row["seed"], row["load"]][event["id"]] > 0.5)
                    for row in rows for event in row["stages"][0] if "exit" in event)
        criteria = dict(
            transient=not any(case["false_pulse"] for case in pulses["pulses"]),
            stale=stale == 0,
            drain=all(row["drained"]["completed"] == COUNT for row in nominal),
            clean=all(row["drained"]["wrong"] == 0 for row in nominal if row["stress"] == "clean"),
            throughput=all(100 * row["live"]["completed"] >=
                           95 * controls[row["seed"], row["load"], row["stress"], "delay"]["live"]["completed"]
                           for row in stress_rows),
            outlet_error=all(row["live"]["wrong"] <=
                             controls[row["seed"], row["load"], row["stress"], "delay"]["live"]["wrong"]
                             for row in stress_rows),
        )
        if all(criteria.values()):
            feasible.append(pole)
        settings.append(dict(pole=pole, pulse_tests=pulses, stale_wrong=stale, criteria=criteria, rows=rows))
        print(pole, criteria, flush=True)
    print("Feasible:", feasible)
    write("sweep", dict(feasible=feasible, settings=settings, controls=list(controls.values())))


def shifted_stream(seed, load):
    values = np.tile([0.5 + side * gap for side, gap in product((-1, 1), (1 / 96, 1 / 24, 1 / 10))], COUNT // 6)
    np.random.default_rng(seed).shuffle(values)
    gaps = np.resize((4, 7, 5, 6) if load == "nominal" else (2, 4, 3, 5), COUNT)
    return values, np.r_[0, np.cumsum(gaps[:-1])], int(gaps.sum())


def realized_cost(row, arrivals):
    checkpoint = row["live"]
    exit_tick = {event["id"]: event["tick"] for event in row["exits"] if event["tick"] <= checkpoint["tick"]}
    waiting = [exit_tick.get(item, checkpoint["tick"]) - start + 1 for item, start in enumerate(arrivals)]
    return float((8 * checkpoint["wrong"] + 4 * len(checkpoint["pending"])) / COUNT + 0.02 * np.mean(waiting))


def train(sweep_path):
    sweep = json.loads(sweep_path.read_text())
    eligible = sweep["feasible"]
    if not eligible:
        raise SystemExit("Training gate failed; no held-out fixtures were generated.")
    pole = initial = eligible[0]
    history = []
    for seeds in TRAIN_SEEDS:
        index = eligible.index(pole)
        neighbors = eligible[max(0, index - 1):index + 2]
        trials = []
        for candidate in neighbors:
            rows, cost = [], []
            for seed, load, skew in product(seeds, GAPS, (1, 3)):
                row = flow(seed, load, f"joint_{skew}", ("dial",), pole=candidate, conditions=TEST_STRESS[f"joint_{skew}"])
                rows.append(row)
                cost.append(realized_cost(row, fixtures(seed, load)[1]))
            trials.append(dict(pole=candidate, cost=sum(cost) / len(cost), rows=rows))
        chosen = min(trials, key=lambda row: (row["cost"], row["pole"] != pole))
        history.append(dict(seeds=seeds, before=pole, after=chosen["pole"], trials=trials))
        pole = chosen["pole"]
    write("training", dict(sweep=sweep_path.name, initial=initial, frozen=pole, history=history))


def transfer(training_path):
    training = json.loads(training_path.read_text())
    poles = {"frozen": training["frozen"], "initial": training["initial"], "delay": 0.5}
    rows, streams = [], []
    for seed, load in product(TEST_SEEDS, GAPS):
        values, arrivals, cutoff = stream = shifted_stream(seed, load)
        streams.append(dict(seed=seed, load=load, values=values.tolist(), arrivals=arrivals.tolist(), cutoff=cutoff))
        for stress, label in product(TEST_STRESS, poles):
            policy = "delay" if label == "delay" else "dial"
            row = flow(seed, load, stress, (policy,), pole=poles[label], stream=stream, conditions=TEST_STRESS[stress])
            rows.append(dict(label=label, **row))
    fixed = {(row["seed"], row["load"], row["stress"]): row for row in rows if row["label"] == "delay"}
    nominal = [row for row in rows if row["label"] == "frozen" and row["load"] == "nominal"]
    criteria = dict(
        drainage=all(row["drained"]["completed"] == COUNT for row in nominal),
        throughput=all(100 * row["live"]["completed"] >=
                       95 * fixed[row["seed"], row["load"], row["stress"]]["live"]["completed"] for row in nominal),
        outlet_error=all(sum(row["live"]["wrong"] for row in nominal if row["stress"] == stress) <=
                         sum(fixed[seed, "nominal", stress]["live"]["wrong"] for seed in TEST_SEEDS)
                         for stress in TEST_STRESS),
    )
    print(criteria)
    write("transfer", dict(training=training_path.name, poles=poles, criteria=criteria, streams=streams,
                           stresses=TEST_STRESS, rows=rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    phase = parser.add_subparsers(dest="phase", required=True)
    phase.add_parser("sweep")
    phase.add_parser("train").add_argument("previous", type=Path)
    phase.add_parser("transfer").add_argument("previous", type=Path)
    args = parser.parse_args()
    if args.phase == "sweep":
        screen()
    elif args.phase == "train":
        train(args.previous)
    else:
        transfer(args.previous)
