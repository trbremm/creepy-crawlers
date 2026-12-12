"""Measure throughput, band accuracy and payload conservation in a local funnel."""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from chevron_probe import SEEDS, THRESHOLD, facing_sockets, geometry, opposed_drive
from t_timing_probe import FAST

LANES = 8
COUNT = 72
DRAIN = 48
REFERENCES = (0.5, 0.5625)
GAPS = {"nominal": (3, 9, 4, 8), "pressure": (2, 3, 2, 5)}
STRESSES = {
    "clean": (0, False, False),
    "skew": (2, False, False),
    "noise": (0, True, False),
    "mismatch": (0, False, True),
    "combined": (2, True, True),
}
POLICIES = ("direct", "delay", "leaky")


def lead_trace(state, majority, pole):
    return np.where(majority, pole * state + 1 - pole, 0)


@dataclass
class Neck:
    policy: str
    reference: float
    contacts: np.ndarray
    gain: np.ndarray
    noise: np.ndarray
    skew: int
    pole: float = 0.5
    mouth: deque = field(default_factory=deque)
    events: list = field(default_factory=list)
    held: int | None = None
    relay: np.ndarray = field(init=False)
    inlet: float = field(init=False)
    accumulated: np.ndarray = field(init=False)
    entry: int = 0

    def __post_init__(self):
        self.relay = np.full((2, LANES), self.reference) * self.gain
        self.inlet = self.reference
        self.accumulated = np.zeros(2)

    def write_lag(self):
        return self.skew

    def write_inlet(self, age, value):
        self.inlet = value

    def permit_lead(self, age):
        return True

    def advance(self, tick, values):
        if self.held is None and self.mouth:
            self.held = self.mouth.popleft()
            self.entry = tick
            self.accumulated.fill(0)
            self.events.append(dict(id=self.held, entry=tick))
        if self.held is None:
            self.inlet = self.reference
            drive = self.reference * self.gain
        else:
            age = tick - self.entry
            if age >= self.write_lag():
                self.write_inlet(age, values[self.held])
            drive = np.array([self.reference, self.inlet])[:, None] * self.gain
            drive += self.noise[self.held, age]
        self.relay += FAST * (drive - self.relay)
        if self.held is None:
            return None

        # The reference side votes for lower; the item side votes for higher.
        votes = (opposed_drive(self.relay[None], self.contacts)[0] > THRESHOLD).mean(axis=1)
        permitted = votes > 0.5
        if self.policy == "delay":
            permitted &= age >= 2
        if self.policy == "leaky":
            self.accumulated += 0.5 * (votes - self.accumulated)
            permitted &= self.accumulated > 0.8
        if self.policy == "dial":
            permitted &= self.permit_lead(age)
            self.accumulated = lead_trace(self.accumulated, permitted, self.pole)
            permitted &= self.accumulated > 0.8
        if not permitted.any():
            return None

        outlet = int(np.flatnonzero(permitted)[0])
        assert permitted.sum() == 1
        self.events[-1].update(exit=tick, outlet=outlet)
        transfer = self.held, outlet
        self.held = None
        return transfer


def fixtures(seed, load):
    values = np.tile([0.5 + sign * offset for sign, offset in
                      product((-1, 1), (1 / 128, 1 / 32, 1 / 8))], COUNT // 6)
    np.random.default_rng(seed).shuffle(values)
    gaps = np.resize(GAPS[load], COUNT)
    return values, np.r_[0, np.cumsum(gaps[:-1])], int(gaps.sum())


def build_neck(seed, stage, policy, conditions, horizon, pole):
    skew, noisy, mismatch = conditions
    rng = np.random.default_rng(np.random.SeedSequence([seed, stage]))
    points = geometry(LANES, rng.uniform(-0.03, 0.03, (3, LANES, 3)), "chevron")
    contacts = facing_sockets(points)
    assert np.array_equal(contacts, np.eye(LANES, dtype=bool))
    gain = rng.uniform(0.99, 1.01, (2, LANES))
    if not mismatch:
        gain.fill(1)
    shape = COUNT, horizon, 2, LANES
    noise = rng.uniform(-0.004, 0.004, shape) if noisy else np.zeros(shape)
    return Neck(policy, REFERENCES[stage], contacts, gain, noise, skew, pole)


def snapshot(tick, arrivals, mouths, waiting, exits, expected):
    delivered = {row["id"] for row in exits}
    remaining = list(waiting)
    for neck in mouths:
        remaining.extend(neck.mouth)
        if neck.held is not None:
            remaining.append(neck.held)
    arrived = np.flatnonzero(arrivals <= tick).tolist()
    assert sorted(remaining + [row["id"] for row in exits]) == arrived
    assert len(exits) == len(delivered)
    wrong = sum(row["band"] != int(expected[row["id"]]) for row in exits)
    return dict(tick=tick, completed=len(exits), correct=len(exits) - wrong, wrong=wrong,
                pending=sorted(remaining))


def flow(seed, load, stress, policies, *, pole=0.5, stream=None, conditions=None, neck_factory=build_neck):
    if stream is None:
        stream = fixtures(seed, load)
    if conditions is None:
        conditions = STRESSES[stress]
    values, arrivals, cutoff = stream
    horizon = cutoff + DRAIN
    necks = [neck_factory(seed, i, policy, conditions, horizon, pole) for i, policy in enumerate(policies)]
    expected = np.searchsorted(REFERENCES[:len(necks)], values, side="right")
    source = dict(zip(arrivals, range(COUNT), strict=True))
    transfer = None
    exits = []
    peak_mouth = [0] * len(necks)
    for tick in range(horizon):
        if tick in source:
            necks[0].mouth.append(source[tick])
        if transfer is not None:
            necks[1].mouth.append(transfer)
            transfer = None
        for stage, neck in enumerate(necks):
            peak_mouth[stage] = max(peak_mouth[stage], len(neck.mouth))
            sent = neck.advance(tick, values)
            if sent is not None:
                item, outlet = sent
                if outlet == 1 and stage == 0 and len(necks) == 2:
                    transfer = item
                else:
                    exits.append(dict(id=item, tick=tick, band=stage + outlet))
        if tick == cutoff - 1:
            live = snapshot(tick, arrivals, necks, [] if transfer is None else [transfer], exits, expected)
    drained = snapshot(tick, arrivals, necks, [] if transfer is None else [transfer], exits, expected)
    first_wrong = sum(row["outlet"] != int(values[row["id"]] > REFERENCES[0])
                      for row in necks[0].events if "exit" in row)
    return dict(seed=seed, load=load, stress=stress, policies=policies, live=live, drained=drained,
                peak_mouth=peak_mouth, stage_gains=[neck.gain.tolist() for neck in necks],
                first_wrong=first_wrong, exits=exits, stages=[neck.events for neck in necks])


def choose(singles):
    by_key = {(row["seed"], row["load"], row["stress"], row["policies"][0]): row for row in singles}
    ranking = []
    checks = {}
    for policy in POLICIES[1:]:
        candidate = [by_key[seed, "nominal", "combined", policy] for seed in SEEDS]
        direct = [by_key[seed, "nominal", "combined", "direct"] for seed in SEEDS]
        wrong = sum(row["live"]["wrong"] for row in candidate)
        baseline = sum(row["live"]["wrong"] for row in direct)
        nominal = [row for row in singles if row["load"] == "nominal" and row["policies"] == (policy,)]
        criteria = dict(
            overall=baseline > 0 and 4 * wrong <= 3 * baseline,
            seeds=sum(b["live"]["wrong"] > 0 and 4 * a["live"]["wrong"] <= 3 * b["live"]["wrong"]
                      for a, b in zip(candidate, direct, strict=True)) >= 2,
            throughput=all(100 * a["live"]["completed"] >= 95 * b["live"]["completed"]
                           for a, b in zip(candidate, direct, strict=True)),
            drainage=all(row["drained"]["completed"] == COUNT for row in nominal),
            clean=all(by_key[seed, "nominal", "clean", policy]["live"]["wrong"]
                      <= by_key[seed, "nominal", "clean", "direct"]["live"]["wrong"] for seed in SEEDS),
        )
        checks[policy] = criteria
        if all(criteria.values()):
            dwell = [event["exit"] - event["entry"] + 1 for row in candidate for event in row["stages"][0]
                     if event.get("exit", row["live"]["tick"] + 1) <= row["live"]["tick"]]
            ranking.append((wrong, -sum(row["live"]["completed"] for row in candidate), np.mean(dwell), policy))
    return (min(ranking)[-1] if ranking else None), checks


def main():
    singles = [flow(seed, load, stress, (policy,))
               for seed, load, stress, policy in product(SEEDS, GAPS, STRESSES, POLICIES)]
    winner, checks = choose(singles)
    cascades = ([] if winner is None else
                [flow(seed, load, stress, (policy, policy))
                 for seed, load, stress, policy in product(SEEDS, GAPS, STRESSES, ("direct", winner))])
    streams = []
    for seed, load in product(SEEDS, GAPS):
        values, arrivals, cutoff = fixtures(seed, load)
        streams.append(dict(seed=seed, load=load, values=values.tolist(), arrivals=arrivals.tolist(), cutoff=cutoff))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"leaky_funnel_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(streams=streams, stresses=STRESSES, references=REFERENCES, checks=checks,
                       selected=winner, single=singles, cascade=cascades), file,
                  separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(checks)
    print(path)


if __name__ == "__main__":
    main()
