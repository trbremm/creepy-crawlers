"""Insert the frozen antipodal sphere between a contact write and lead release."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

from leaky_funnel_probe import COUNT, GAPS, SEEDS, Neck, build_neck, fixtures, flow

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ribbon" / "tree"))
import spherevol as sphere

TICKS = 48
MODES = ("ungated", "legacy_delay", "matched_delay", "receiver", "sphere_early", "sphere_write")
CASES = ("on_time", "two_ticks", "varied_repeat")
POLE = 0.60


@torch.no_grad()
def profiles():
    sh = sphere.Shape(2.0, geometry="sphere")
    ports = np.random.default_rng(515).choice(sh.n, 12, replace=False)
    read = (sh.T[ports] < sphere.HIT).numpy()
    out = {}
    for seed in (1, 2, 3):
        model = sphere.Vol(seed)
        artifact = f"sphere_sphere_s{seed}.pt"
        checkpoint = ROOT / "ribbon" / "tree" / "runs" / artifact
        model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True)["state"])
        traces, first = {}, {}
        for cue in (None, 0, 1, 2, 3, 4):
            scores = torch.stack(model.run(sh, torch.tensor(ports), list(range(1, TICKS + 1)),
                                           pulse_at=1 if cue is None else cue + 1, pulse=cue is not None)).numpy()
            local = np.where(read[None], scores, -np.inf).max(axis=-1)
            other = np.where(~read[None], scores, -np.inf).max(axis=-1)
            confirmations = []
            for slot in range(len(ports)):
                ready = np.flatnonzero(local[:, slot] > 0)
                confirmations.append(int(ready[0]) if ready.size else None)
            label = str(cue)
            first[label] = confirmations
            traces[label] = dict(port_max=local.T.tolist(), outside_max=other.T.tolist())
        calibrated = [age for age in first["2"][:6] if age is not None]
        matched = round(float(np.median(calibrated))) if calibrated else TICKS
        assert matched >= 0
        out[seed] = dict(checkpoint=artifact, points=sh.n, ports=ports.tolist(), calibration_count=6,
                         first=first, matched_delay=matched, traces=traces)
    return out


class Junction(Neck):
    def write_lag(self):
        return int(self.lags[self.held])

    def write_inlet(self, age, value):
        super().write_inlet(age, value)
        self.events[-1].setdefault("write_age", age)

    def permit_lead(self, age):
        event = self.events[-1]
        if "confirm_age" in event:
            return True
        write = event.get("write_age")
        if self.mode == "matched_delay":
            ready = age >= self.profile["matched_delay"]
        elif self.mode == "receiver":
            ready = write is not None
        elif self.mode in ("sphere_early", "sphere_write"):
            cue = 0 if self.mode == "sphere_early" else write
            first = self.profile["first"][str(cue)][self.port]
            ready = first is not None and age >= first
        else:
            ready = True
        if ready:
            event["confirm_age"] = age
        return ready


def stream(seed, load, case):
    values, arrivals, cutoff = fixtures(seed, load)
    if case == "varied_repeat":
        half = np.tile([0.5 + sign * gap for sign, gap in product((-1, 1), (1 / 128, 1 / 32, 1 / 8))], COUNT // 12)
        rng = np.random.default_rng(np.random.SeedSequence([seed, 414]))
        rng.shuffle(half)
        values = np.repeat(half, 2)
        lags = rng.integers(0, 5, size=COUNT)
    else:
        lags = np.full(COUNT, 0 if case == "on_time" else 2)
    return (values, arrivals, cutoff), lags


def trial(seed, load, case, sphere_seed, profile, mode):
    inputs, lags = stream(seed, load, case)
    port = 6 + SEEDS.index(seed) * 2 + int(load == "pressure")

    def factory(world_seed, stage, policy, conditions, horizon, pole):
        neck = build_neck(world_seed, stage, policy, conditions, horizon, pole)
        part = Junction(policy, neck.reference, neck.contacts, neck.gain, neck.noise, neck.skew, pole)
        part.mode, part.lags, part.port, part.profile = mode, lags, port, profile
        return part

    policy = "delay" if mode == "legacy_delay" else "dial"
    row = flow(seed, load, case, (policy,), pole=POLE, stream=inputs,
               conditions=(0, True, True), neck_factory=factory)
    return dict(mode=mode, sphere_seed=sphere_seed, port=port, **row)


def main():
    sphere_parts = profiles()
    rows = []
    # Replay the original two-release fixture first, before acquiring other streams.
    for sphere_seed, mode in product(sphere_parts, MODES):
        rows.append(trial(47, "nominal", "two_ticks", sphere_seed, sphere_parts[sphere_seed], mode))
    for seed, load, case, sphere_seed, mode in product(SEEDS, GAPS, CASES, sphere_parts, MODES):
        if (seed, load, case) != (47, "nominal", "two_ticks"):
            rows.append(trial(seed, load, case, sphere_seed, sphere_parts[sphere_seed], mode))

    streams = []
    for seed, load, case in product(SEEDS, GAPS, CASES):
        (values, arrivals, cutoff), lags = stream(seed, load, case)
        streams.append(dict(seed=seed, load=load, case=case, values=values.tolist(), arrivals=arrivals.tolist(),
                            cutoff=cutoff, write_lags=lags.tolist()))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"sphere_junction_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(ticks=TICKS, profiles=sphere_parts, rows=rows, streams=streams), file,
                  separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


if __name__ == "__main__":
    main()
