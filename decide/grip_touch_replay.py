"""Replay archived goal evidence with a causal touch cue and a neutral control."""

import gzip
import json
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "library"))
import density
import lib
import port

ARCHIVE = "886d8f3a"
QUERY = 10  # 20 ms simulator ticks per 0.2 s shelf tick
GATE = 0.5


def contact_loss(values):
    """Report quiet after established touch; a new touch clears the report."""
    present = quiet = 0
    armed = False
    cue = []
    for value in values:
        present = present + 1 if value > 0 else 0
        quiet = quiet + 1 if value == 0 else 0
        armed = armed or present >= 2
        cue.append(int(armed and quiet >= 2))
    return cue


def first_on(values):
    return next((i for i, value in enumerate(values) if value), None)


def released(trace):
    return max(row["tick"] for row in trace if row["contacts"]) + 1


def bolt_controls():
    def load(name):
        blob = subprocess.check_output(
            ["git", "show", f"{ARCHIVE}:docs/energy/results/bolt_{name}.json.gz"], cwd=ROOT
        )
        return json.loads(gzip.decompress(blob))

    def sensor(trace):
        live = [row for row in trace if row["tick"] >= 0]
        assert [row["tick"] for row in live] == list(range(len(live)))
        return first_on(contact_loss(max(map(abs, row["field"])) for row in live))

    release = []
    for row in load("release"):
        outcome = row["fresh"]["outcome"]
        trace = row["fresh"]["trace"]
        release.append(dict(
            seed=row["seed"], site=row["site"], radius=row["radius"],
            held=outcome["held"], drop_end=outcome["drop_end"],
            final_contact_loss_tick=None if outcome["touching_end"] else released(trace),
            first_cue_tick=sensor(trace), supported_control_held=row["steady"]["outcome"]["held"],
        ))
    placement = []
    for row in load("loaded_patch"):
        for pair in row["pairs"]:
            placement.append(dict(
                seed=row["seed"], history=pair["history"],
                arms={name: dict(
                    held=pair[name]["outcome"]["held"],
                    first_cue_tick=sensor(pair[name]["trace"]),
                ) for name in ("loaded", "quiet")},
            ))
    return dict(release=release, placement=placement)


def react(strip, evidence):
    state = strip.zeros(1)
    urge = []
    for value in evidence:
        state, arrow = strip.step(state, torch.tensor([[[value, 0.0]]], dtype=torch.float32))
        urge.append(float(port.turn(torch.tensor([1.0, 0.0]), arrow[:, 1])[0, 0]))
    urge[0] = 0  # archived bridge primes the field with no initial action readout
    return urge


def sample_loss(row, ticks):
    samples = row["samples"]
    assert [sample["tick"] for sample in samples] == list(range(len(samples)))
    cue = contact_loss(sample["touch"] for sample in samples)
    return first_on(cue), [cue[tick] for tick in ticks]


def gate_tick(ticks, urge):
    return next((tick for tick, value in zip(ticks, urge) if value >= GATE), None)


def replay_pair(strip, active, neutral):
    # Use the neutral episode's entire progress prefix on both arms.
    timeline = [sample for sample in neutral["trace"] if sample["tick"] <= active["tick"]]
    ticks = [sample["tick"] for sample in timeline]
    assert ticks == list(range(0, len(ticks) * QUERY, QUERY))
    progress = [sample["evidence"] for sample in timeline]
    original = react(strip, progress)
    _, quiet_cue = sample_loss(neutral, ticks)
    first_loss_cue, active_cue = sample_loss(active, ticks)

    def added(cue):
        return react(strip, [max(value, loss) for value, loss in zip(progress, cue)])

    neutral_control = added([0] * len(ticks))
    assert original == neutral_control
    hold_with_touch = added(quiet_cue)
    active_with_touch = added(active_cue)
    onset = active["last"] + 1 if active["slipped"] else None
    before_loss = [a - h for tick, a, h in zip(ticks, active_with_touch, hold_with_touch)
                   if onset is not None and tick < onset]
    return dict(
        geometry=[active["segment"], active["degrees"]], shelf_seed=active["partSeed"],
        archived_trigger_tick=active["trigger"], active_slipped=bool(active["slipped"]),
        active_delivered=bool(active["delivered"]), physical_loss_tick=onset,
        first_active_cue_tick=first_loss_cue,
        original_gate_tick=gate_tick(ticks, original),
        neutral_gate_tick=gate_tick(ticks, neutral_control),
        hold_touch_gate_tick=gate_tick(ticks, hold_with_touch),
        active_touch_gate_tick=gate_tick(ticks, active_with_touch),
        hold_decision_changes=sum((a >= GATE) != (b >= GATE) for a, b in zip(original, hold_with_touch)),
        max_pre_loss_separation=max(before_loss, default=None),
        tick=ticks, progress=progress, original=original,
        hold_touch=hold_with_touch, active_touch=active_with_touch,
        hold_cue=quiet_cue, active_cue=active_cue,
    )


@torch.no_grad()
def main(source):
    rows = json.loads(source.read_text(encoding="utf-8-sig"))
    torch.set_num_threads(1)
    density.JIT1 = False
    strips = {}
    for seed in (1, 2):
        part = lib.load(f"nangle_avg_s{seed}")
        strips[seed] = density.DenseStrip([None, part, part], 1, True, np.random.default_rng(1919))
    errors = []
    pairs = {}
    for row in rows:
        strip = strips[row["partSeed"]]
        trace = row["trace"]
        predicted = react(strip, [sample["evidence"] for sample in trace])
        errors.extend(abs(value - sample["urge"]) for value, sample in zip(predicted, trace))
        key = row["segment"], row["degrees"], row["partSeed"]
        pairs.setdefault(key, {})[row["active"]] = row
    assert max(errors) < 1e-6, "The shelf reconstruction must reproduce the archived baseline."
    assert len(rows) == 48 and len(pairs) == 24
    results = [replay_pair(strips[key[2]], pair[True], pair[False]) for key, pair in pairs.items()]
    slips = [row for row in results if row["active_slipped"]]
    delays = [row["first_active_cue_tick"] - row["physical_loss_tick"]
              for row in slips if row["first_active_cue_tick"] is not None]
    report = dict(archived_urge_max_error=max(errors), bolt=bolt_controls(), spatial=results)
    print(json.dumps(report, indent=2, allow_nan=False))
    print(f"{len(slips)} spatial slips, {len(delays)} detected, cue delay ticks {delays}, "
          f"median {statistics.median(delays) if delays else None}", file=sys.stderr)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
