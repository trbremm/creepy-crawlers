"""Compare transient and held contact confirmation for stock tentacle wrapping."""

from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import tentrfg as stock

HERE = Path(__file__).resolve().parent
VOLUMES = HERE.parent / "volumes"
sys.path.insert(0, str(VOLUMES))
from engine import Compiler, Runner


ARMS = ("stock", "rolling", "held")
SEEDS = (1_410_100, 1_410_200, 1_410_300)
SIZES = (12, 16)
COUNT = 18


class BufferedWrap:
    def __init__(self, world, touch, arm, program):
        self.arm = arm
        self.sign = -touch["side"]
        self.first = touch["seg"] + 1
        self.q = world.T.d.qpos[:world.n].copy()
        self.reference = self.q.copy()
        self.buffers = [Runner.from_program(program) for _ in range(self.first, world.n)]
        self.slots = {k: v[0] for k, v in program["inputs"].items()}
        self.done = np.zeros(world.n, dtype=bool)
        self.paused = set()
        self.resumed = set()
        self.restart_count = 0
        self.handover = None

    def __call__(self, world, own, points, tick):
        if self.handover is None:
            self.handover = tick
        contacts = world.contacts()
        for j, buffer in enumerate(self.buffers, self.first):
            touching = int(j in contacts or (j + 1 in contacts))
            signed_travel = self.sign * (world.T.d.qpos[j] - self.reference[j])
            row = buffer.step(((self.slots["capture"], True),
                               (self.slots["load"], Fraction(touching)),
                               (self.slots["travel"], Fraction(round(signed_travel * 10**6), 10**6))))
            recent = sum(v == "1" for v in row[:12]) >= 3
            if recent:
                self.done[j] = True
            if self.done[j] if self.arm == "held" else recent:
                self.paused.add(j)
                continue
            next_q = float(np.clip(self.q[j] + self.sign * 2 * stock.DTT,
                                   -stock.tt.JMAX, stock.tt.JMAX))
            if next_q != self.q[j] and j in self.paused:
                self.restart_count += 1
                self.resumed.add(j)
                self.paused.remove(j)
            self.q[j] = next_q
        return stock.F.acts_for(self.q, world)


def episode(obj, n, arm, program, track=False):
    rem = []

    def make(world):
        def factory(w, info):
            controller = (stock.WrapRule(w, info, rate=2.0) if arm == "stock"
                          else BufferedWrap(w, info, arm, program))
            rem.append(controller)
            return controller
        return stock.Switch(world, 1, "true", "wrap", wrap_factory=factory)

    result = stock.episode(obj, n, make, record=track)
    ctl = rem[0] if rem else None
    if isinstance(ctl, BufferedWrap):
        result.update(completed_joints=int(ctl.done.sum()), restart_joints=len(ctl.resumed),
                      restart_count=ctl.restart_count, handover=ctl.handover)
    else:
        result.update(completed_joints=None, restart_joints=None, restart_count=None, handover=None)
    if track:
        result["trace"] = [[pos.round(5).tolist(), center.round(5).tolist(), float(angle)]
                           for pos, center, angle in result["trace"][::2]]
        result.pop("world")
    return result


def main():
    if (stock.T_DROP, stock.T_END, stock.TP) != (5.0, 7.0, 1.0) or stock.E("REACH", "pose") != "pose":
        raise SystemExit("Use stock pose reach and T_DROP=5 T_END=7 TP=1")
    descriptor = json.loads((VOLUMES / "examples" / "reflex_history_buffer.json").read_text())
    program = Compiler(descriptor).build()
    rows = []
    for n, seed in product(SIZES, SEEDS):
        for i, obj in enumerate(stock.sample_objects(COUNT, seed)):
            for arm in ARMS:
                r = episode(obj, n, arm, program, track=i == 0)
                rows.append(dict(n=n, seed=seed, index=i, arm=arm, object=obj, **r))
        print(f"{n} segments, seed {seed}: {len(rows)} arm-worlds", flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"tentacle_wrap_buffer_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(engine=stock.mujoco.__version__, rows=rows), file,
                  separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
