"""Matched closed-loop probe of short reverse corrections on the shelf crawler."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import torch

import reverse as rev


ARMS = ("shelf", "fixed", "fading", "dopamine", "both")
KINDS = ("wall", "pocket", "wedge", "tight")
BUGS = "ABC"
CHANNELS = ("push", "turn")
DT = rev.C.DT
BLOCK = round(0.5 / DT)
PULSE = 3 * BLOCK
PRELUDE = 8 * BLOCK
HORIZON = 32 * BLOCK
GEAR = "gear_avg_s1_r"


@dataclass
class Window:
    axial: float = 0.0
    yaw: float = 0.0
    steer: float = 0.0
    contact: bool = False
    forward: bool = True

    def add(self, bug, steer, gear):
        self.axial += bug.vf / BLOCK
        self.yaw += bug.om / BLOCK
        self.steer += steer / BLOCK
        self.contact |= bool(bug.e.touch.any())
        self.forward &= gear > 0

    @property
    def directed_yaw(self):
        return self.yaw * np.sign(self.steer)

    def stall(self):
        if self.forward and self.contact:
            if abs(self.steer) >= 0.60 and self.directed_yaw < 0.12:
                return "turn"
            if self.axial < 0.25:
                return "push"
        return None

    def relief(self, channel):
        if not self.forward:
            return False
        if channel == "turn":
            return bool(abs(self.steer) >= 0.30 and self.directed_yaw >= 0.24)
        return bool(self.axial >= 0.50)


@dataclass
class Stall:
    channel: str | None = None
    count: int = 0

    def observe(self, channel):
        self.count = (self.count + 1 if channel == self.channel else 1) if channel else 0
        self.channel = channel


@dataclass
class Correction:
    start: int
    channel: str | None
    ticks: int = 0
    checks: list = field(default_factory=list)
    prediction: float | None = None
    payoff: float | None = None
    surprise: float | None = None

    def finish(self, prediction):
        self.prediction = prediction
        self.payoff = sum(self.checks) / 2 - self.ticks * DT / 3
        self.surprise = self.payoff - prediction


class ShortReverse:
    def __init__(self, arm):
        self.fading = arm in ("fading", "both")
        self.dopamine = arm in ("dopamine", "both")
        self.trace = dict.fromkeys(CHANNELS, 0.0)
        self.q = dict.fromkeys(CHANNELS, 0.0)

    def ready(self, stall):
        channel = stall.channel
        return channel is not None and stall.count + 2 * self.q[channel] - 2 * self.trace[channel] >= 2

    def begin(self, channel):
        if self.fading:
            self.trace[channel] = 1.0

    def tick(self, active):
        for channel in CHANNELS:
            if channel != active:
                self.trace[channel] *= 2 ** (-DT / 2)

    def credit(self, bout):
        channel = bout.channel
        bout.finish(self.q[channel])
        if self.dopamine:
            self.q[channel] += 0.5 * bout.surprise


@torch.no_grad()
def episode(kind, name, seed, arm, path=None):
    world, target = rev.scene(kind, np.random.default_rng(seed), 12)
    body_seed = seed + 100_000
    bug = rev.Bug(name, 12, world, body_seed)
    shelf = rev.GearCell(GEAR, dens=1) if arm == "shelf" else None
    probe = ShortReverse(arm) if shelf is None else None
    stall = Stall()
    w = Window()
    steer = 0.0
    release = initial = recovery = None
    productive = stalled = 0
    stall_blocks = dict.fromkeys(CHANNELS, 0)
    bouts = []
    active = pending = None
    eaten = False

    for tick in range(PRELUDE + HORIZON):
        if release is not None and tick == release + HORIZON:
            break
        _, eye, feel = bug.senses(target)
        gear, scale = 1.0, 1.0
        if release is not None:
            if shelf is not None:
                gear, scale = shelf(rev.obs(bug, eye, feel, steer))
            elif active is not None and active.ticks < PULSE:
                gear, scale = -1.0, 0.0
            elif active is None and pending is None and tick % BLOCK == 0 and probe.ready(stall):
                gear, scale = -1.0, 0.0
                probe.begin(stall.channel)

        if gear < 0:
            if active is None:
                active = Correction(tick, stall.channel)
                bouts.append(active)
                pending = None
                stall.observe(None)
            active.ticks += 1
        elif active is not None:
            pending, active = active, None

        if probe is not None:
            probe.tick(active.channel if active is not None else None)
        if path is not None and tick % 5 == 0:
            centers = bug.e.to_world(bug.e.shape()[0])
            path.append([*centers.round(3).ravel().tolist(), int(gear < 0)])
        steer = bug.step(eye, gear, scale)
        w.add(bug, steer, gear)
        elapsed = tick + 1

        if elapsed % BLOCK == 0:
            channel = w.stall()
            stall.observe(channel)
            if release is None and (stall.count >= 2 or elapsed == PRELUDE):
                release = elapsed
                initial = channel if stall.count >= 2 else None
            elif release is not None:
                if channel:
                    stalled += BLOCK
                    stall_blocks[channel] += 1
                if initial and recovery is None:
                    productive = productive + 1 if w.relief(initial) else 0
                    if productive == 2:
                        recovery = elapsed - release
                if pending is not None and pending.channel is not None and w.forward:
                    pending.checks.append(w.relief(pending.channel))
                    if len(pending.checks) == 2:
                        if probe is not None:
                            probe.credit(pending)
                        else:
                            pending.finish(0.0)
                        pending = None
            w = Window()

        eaten = bool(np.linalg.norm(target - bug.head()) < rev.BG.EAT)
        if eaten:
            break

    definitive = [bout for bout in bouts if len(bout.checks) == 2]
    dt = lambda ticks: round(ticks * DT, 6)
    return dict(
        arm=arm, kind=kind, bug=name, world_seed=seed, body_seed=body_seed,
        initial_stall=initial, release_s=None if release is None else dt(release),
        elapsed_s=dt(elapsed), intervention_s=dt(elapsed - release) if release is not None else 0,
        recovery_s=None if recovery is None else dt(recovery), reached_food=eaten,
        stalled_forward_s=dt(stalled), stall_blocks=stall_blocks,
        reverse_s=dt(sum(b.ticks for b in bouts)),
        wasted_reverse_s=dt(sum(b.ticks for b in definitive if not all(b.checks))),
        unscored_reverse_s=dt(sum(b.ticks for b in bouts if len(b.checks) < 2)),
        false_triggers=len(bouts) if kind == "tight" else 0,
        starts_without_stall=sum(b.channel is None for b in bouts),
        bouts=[vars(b) for b in bouts],
    )


def run_world(job):
    kind, bug, seed = job
    return [episode(kind, bug, seed, arm) for arm in ARMS]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if rev.BEND != "leaky" or rev.BS.FOLLOW != "follow_chain_avg_s3" or rev.BS.LEGS != 0:
        parser.error("Use BEND=leaky FOLLOW=follow_chain_avg_s3 LEGS=0")

    jobs = [(kind, bug, 1_248_700 + 10_000 * k + 100 * b + i)
            for k, kind in enumerate(KINDS) for b, bug in enumerate(BUGS) for i in range(6)]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(rev.OUT) / f"motor_probe_{stamp}.json"
    rows = []
    if args.workers == 1:
        results = map(run_world, jobs)
        rows = [row for world in results for row in world]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for index, world in enumerate(pool.map(run_world, jobs), 1):
                rows.extend(world)
                if index % 6 == 0:
                    print(f"{index}/{len(jobs)} matched worlds", flush=True)

    for offset in range(0, len(rows), len(ARMS)):
        matched = rows[offset:offset + len(ARMS)]
        assert len({(r["release_s"], r["initial_stall"]) for r in matched}) == 1
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(dt=DT, gear=GEAR, follow=rev.BS.FOLLOW, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
