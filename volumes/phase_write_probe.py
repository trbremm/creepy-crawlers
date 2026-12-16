"""A phase-marked socket for the sorting neck, read without a write-event input."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from leaky_funnel_probe import COUNT, FAST, GAPS, LANES, SEEDS, build_neck, flow
from sphere_junction_probe import Junction, POLE, stream

AMPLITUDE = 0.25
BOUNDARY = 0.10
MODES = ("ungated", "receiver", "phase", "phase_early", "phase_silent")
CASES = ("on_time", "two_ticks", "varied_repeat", "split_repeat")


class PhaseReader:
    def __init__(self):
        self.last = -1
        self.ready = False

    def begin(self):
        self.ready = False

    def step(self, differential):
        # The previous acknowledgement supplies the orientation of this seam.
        if not self.ready and np.count_nonzero(-self.last * differential > BOUNDARY) > len(differential) / 2:
            self.last *= -1
            self.ready = True
        return self.ready


class PhaseJunction(Junction):
    def configure(self, mode, lags, marker_lags, noise):
        self.mode = mode
        self.lags = lags
        self.marker_lags = marker_lags
        self.marker_noise = noise
        self.sender_phase = -1
        self.field = np.full(LANES, -AMPLITUDE)
        self.reader = PhaseReader()

    def permit_lead(self, age):
        if self.mode in ("ungated", "receiver"):
            return super().permit_lead(age)
        if age == 0:
            self.sender_phase *= -1
            self.reader.begin()
        old_phase = -self.sender_phase
        delay = self.marker_lags[self.held]
        transmitted = self.sender_phase if age >= delay and self.mode != "phase_silent" else old_phase
        marker = transmitted * AMPLITUDE + self.marker_noise[self.held, age]
        # This is the differential of the paired rail update. The common mode
        # follows the unchanged scalar relay in Neck.advance.
        self.field += FAST * (marker - self.field)
        ready = self.reader.step(self.field)
        if ready:
            self.events[-1].setdefault("confirm_age", age)
        return ready


def trial(seed, load, case, mode):
    inputs, lags = stream(seed, load, "varied_repeat" if case == "split_repeat" else case)
    rng = np.random.default_rng(np.random.SeedSequence([seed, 610]))
    offsets = rng.choice((-2, -1, 1, 2), size=COUNT)
    marker_lags = np.maximum(0, lags + offsets) if case == "split_repeat" else lags
    if mode == "phase_early":
        marker_lags = np.zeros_like(lags)

    def factory(world_seed, stage, policy, conditions, horizon, pole):
        neck = build_neck(world_seed, stage, policy, conditions, horizon, pole)
        part = PhaseJunction(policy, neck.reference, neck.contacts, neck.gain, neck.noise, neck.skew, pole)
        part.configure(mode, lags, marker_lags, rng.uniform(-0.04, 0.04, (COUNT, horizon, LANES)))
        return part

    row = flow(seed, load, case, ("dial",), pole=POLE, stream=inputs,
               conditions=(0, True, True), neck_factory=factory)
    values, arrivals, cutoff = inputs
    return dict(mode=mode, write_lags=lags.tolist(), marker_lags=marker_lags.tolist(),
                values=values.tolist(), arrivals=arrivals.tolist(), cutoff=cutoff, **row)


def summarize(rows):
    by_key = {(r["seed"], r["load"], r["stress"], r["mode"]): r for r in rows}
    phase = [r for r in rows if r["mode"] == "phase" and r["stress"] != "split_repeat"]
    nominal = [r for r in phase if r["load"] == "nominal"]
    silent = [r for r in rows if r["mode"] == "phase_silent"]
    checks = dict(
        no_early=all("write_age" in e and e["confirm_age"] >= e["write_age"]
                     for r in phase for e in r["stages"][0] if "confirm_age" in e),
        nominal_outlets=all(r["live"]["wrong"] <= by_key[r["seed"], r["load"], r["stress"], "receiver"]["live"]["wrong"]
                            for r in nominal),
        nominal_throughput=all(100 * r["live"]["completed"] >= 95 *
                               by_key[r["seed"], r["load"], r["stress"], "receiver"]["live"]["completed"]
                               for r in nominal),
        nominal_drained=all(r["drained"]["completed"] == COUNT for r in nominal),
        quiet=all("confirm_age" not in e for r in silent for e in r["stages"][0]),
    )
    replay = by_key[47, "nominal", "two_ticks", "phase"]
    original = by_key[47, "nominal", "two_ticks", "ungated"]
    assert [(e["id"], e["tick"], e["band"]) for e in original["exits"] if e["id"] in (19, 55)] == [
        (19, 117, 1), (55, 331, 1)]
    events = [e for e in replay["stages"][0] if e["id"] in (19, 55)]
    checks["both_original_routes"] = len(events) == 2 and all(e.get("outlet") == 0 and
                                                                e["write_age"] <= e["confirm_age"] <
                                                                e["exit"] - e["entry"] for e in events)
    return checks, events


def main():
    rows = [trial(seed, load, case, mode) for seed, load, case, mode in product(SEEDS, GAPS, CASES, MODES)]
    checks, replay = summarize(rows)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"phase_write_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(checks=checks, replay=replay, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(checks)
    print(path)


if __name__ == "__main__":
    main()
